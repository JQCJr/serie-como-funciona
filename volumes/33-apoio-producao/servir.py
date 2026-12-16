"""O modelo da feira como serviço HTTP: saúde, classificação, validação e registro.

Uso: python3 servir.py run [--port 8030] [--batch] [--host 0.0.0.0]   (serve até Control-C)
     python3 servir.py demo                         (sobe, faz seis pedidos e para)
"""
import argparse
import json
import queue
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from modelo import Modelo

LIMITE = 500             # caracteres: um texto maior é recusado antes de chegar ao modelo


class Lotes:
    """Junta pedidos que chegam quase juntos e classifica todos em uma chamada só."""

    def __init__(self, modelo, tamanho=16, espera=0.005):
        self.modelo, self.tamanho, self.espera = modelo, tamanho, espera
        self.fila = queue.Queue()
        self.lotes = []                                    # tamanho de cada lote, para conferir
        threading.Thread(target=self._trabalhar, daemon=True).start()

    def classificar(self, texto):
        pronto, caixa = threading.Event(), []
        self.fila.put((texto, pronto, caixa))
        pronto.wait()
        return caixa[0]

    def _trabalhar(self):
        while True:
            itens = [self.fila.get()]                      # espera o primeiro pedido
            limite = time.perf_counter() + self.espera
            while len(itens) < self.tamanho:               # e junta os que chegarem em 5 ms
                resta = limite - time.perf_counter()
                if resta <= 0:
                    break
                try:
                    itens.append(self.fila.get(timeout=resta))
                except queue.Empty:
                    break
            self.lotes.append(len(itens))
            respostas = self.modelo.classificar([t for t, _, _ in itens])
            for (_, pronto, caixa), r in zip(itens, respostas):
                caixa.append(r)
                pronto.set()


class Um:
    """Um pedido por vez: cada texto é uma chamada do modelo."""

    def __init__(self, modelo):
        self.modelo, self.trava = modelo, threading.Lock()

    def classificar(self, texto):
        with self.trava:
            return self.modelo.classificar([texto])[0]


def criar(modelo, em_lotes=False, porta=0, registro=None, host='127.0.0.1'):
    executor = Lotes(modelo) if em_lotes else Um(modelo)
    versao = modelo.ficha['versao']

    class Atendente(BaseHTTPRequestHandler):
        def log_message(self, *args):                      # o registro é o nosso, em JSON
            pass

        def responder(self, status, corpo, inicio, extra=None):
            dados = json.dumps(corpo, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)
            if registro is not None:
                ms = round((time.perf_counter() - inicio) * 1000, 2)
                linha = {'rota': self.path, 'status': status, 'ms': ms}
                registro.append({**linha, **(extra or {})})

        def do_GET(self):
            inicio = time.perf_counter()
            if self.path == '/saude':
                self.responder(200, {'ok': True, 'versao': versao}, inicio)
            elif self.path == '/estado':
                lotes = getattr(executor, 'lotes', [])
                estado = {'lotes': len(lotes), 'pedidos_em_lotes': sum(lotes)}
                self.responder(200, estado, inicio)
            else:
                self.responder(404, {'erro': 'rota desconhecida'}, inicio)

        def do_POST(self):
            inicio = time.perf_counter()
            if self.path != '/classificar':
                return self.responder(404, {'erro': 'rota desconhecida'}, inicio)
            tamanho = int(self.headers.get('Content-Length', 0))
            try:
                pedido = json.loads(self.rfile.read(tamanho))
            except (json.JSONDecodeError, UnicodeDecodeError):
                return self.responder(400, {'erro': 'o corpo não é JSON'}, inicio)
            texto = pedido.get('texto') if isinstance(pedido, dict) else None
            if not isinstance(texto, str) or not texto.strip():
                return self.responder(400, {'erro': 'falta o campo texto'}, inicio)
            if len(texto) > LIMITE:
                erro = f'texto com mais de {LIMITE} caracteres'
                return self.responder(400, {'erro': erro}, inicio)
            tema, conf = executor.classificar(texto)
            self.responder(200, {'tema': tema, 'confianca': conf, 'versao': versao}, inicio,
                           {'tema': tema, 'confianca': conf})

    servidor = ThreadingHTTPServer((host, porta), Atendente)
    servidor.executor = executor
    return servidor


def pedir(url, corpo=None):
    """Um pedido HTTP; devolve (status, corpo em JSON)."""
    if corpo is None or isinstance(corpo, bytes):
        dados = corpo
    else:
        dados = json.dumps(corpo).encode()
    req = urllib.request.Request(url, data=dados, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def demo():
    registro = []
    servidor = criar(Modelo(), registro=registro)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{servidor.server_port}'
    casos = [('GET /saude', None), ('POST /classificar', {'texto': 'Vocês abrem no domingo?'}),
             ('POST /classificar', {'texto': 'Aceitam cartão?'}),
             ('POST /classificar', b'{texto: sem aspas}'),
             ('POST /classificar', {'mensagem': 'campo errado'}),
             ('POST /classificar', {'texto': 'x' * 501})]
    for rotulo, corpo in casos:
        status, resposta = pedir(base + rotulo.split()[1], corpo)
        if isinstance(corpo, bytes):
            mostra = corpo.decode()
        else:
            mostra = json.dumps(corpo, ensure_ascii=False) if corpo else ''
        if len(mostra) > 40:
            mostra = mostra[:24] + '…' + mostra[-12:]
        print(f'{rotulo} {mostra}'.rstrip())
        print(f'   {status} {json.dumps(resposta, ensure_ascii=False)}')
    servidor.shutdown()
    print('registro, uma linha JSON por pedido, sem os tempos:')
    for linha in registro:
        sem_tempo = {k: v for k, v in linha.items() if k != 'ms'}
        print('  ', json.dumps(sem_tempo, ensure_ascii=False))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('run', 'demo'))
    cli.add_argument('--port', dest='porta', type=int, default=8030)
    cli.add_argument('--batch', dest='lotes', action='store_true')
    cli.add_argument('--host', default='127.0.0.1')   # 0.0.0.0 dentro de um contêiner
    opt = cli.parse_args()
    if opt.modo == 'demo':
        demo()
        return
    servidor = criar(Modelo(), opt.lotes, opt.porta, host=opt.host)
    print(f'servindo em http://{opt.host}:{opt.porta} | Control-C para parar', file=sys.stderr)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
