"""Um serviço de ensaio que imita a API de chat do Ollama, sem modelo nenhum.

Serve para ver as mensagens HTTP e testar os adaptadores sem instalar nada.
As "personas" abaixo são regras escritas à mão que imitam comportamentos de
um modelo de linguagem. Nenhuma delas é um modelo de linguagem.

  python3 ensaio.py run 001 --persona apressado
  python3 ensaio.py run 001 --persona tagarela --api tools
  python3 ensaio.py serve            (deixa o serviço na porta 11435)
"""

import argparse
import json
import random
import textwrap
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from feira import ler_catalogo
from motores import com_ollama, por_regras
from outra_ordem import media_primeiro

PERSONAS = ('cuidadoso', 'media-primeiro', 'apressado', 'tagarela', 'instavel')


def decidir_como(persona, semente, tarefa, livro, fatos, chamadas):
    """Devolve uma proposta, ou um texto solto, conforme a persona e a rodada."""
    certa = por_regras(tarefa, livro, fatos, [])
    if persona == 'media-primeiro':
        return media_primeiro(tarefa, livro, fatos, [])
    if persona == 'apressado' and chamadas == 0 and tarefa == 'cobertura':
        return {'acao': 'prever_vendas', 'argumentos': {'livro': livro}}
    if persona == 'tagarela' and chamadas == 0:
        return 'Claro! Vou começar consultando o estoque do livro.'
    if persona == 'instavel':
        sorteio = random.Random(f'{semente}-{chamadas}-{sorted(fatos)}')
        if sorteio.random() < 0.25:
            deslize = sorteio.choice(('concluir', 'consultar_estoque', 'prever_vendas'))
            return {'acao': deslize, 'argumentos': {'livro': livro}}
    return certa


def ler_pedido(pedido):
    """Recupera tarefa, livro, fatos e número de chamadas dos dois formatos de pedido."""
    mensagens = pedido['messages']
    if 'tools' not in pedido:
        contexto = json.loads(mensagens[1]['content'])
        return (
            contexto['tarefa'],
            contexto['livro'],
            contexto['fatos'],
            len(contexto['eventos']),
        )
    pergunta = json.loads(mensagens[1]['content'])
    fatos = {}
    for m in mensagens:
        if m['role'] == 'tool':
            fatos.update(json.loads(m['content']))
    chamadas = sum(m['role'] in ('tool', 'user') for m in mensagens[2:])
    return pergunta['tarefa'], pergunta['livro'], fatos, chamadas


class Servico(BaseHTTPRequestHandler):
    registro = None  # lista em que cada troca é guardada, quando alguém a fornece

    def do_POST(self):
        pedido = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        nome, _, semente = pedido['model'].partition('@')
        persona = nome.replace('ensaio:', '')
        if self.path != '/api/chat' or persona not in PERSONAS:
            self.responder(404, {'error': f"model '{pedido['model']}' not found"})
            return
        tarefa, livro, fatos, chamadas = ler_pedido(pedido)
        proposta = decidir_como(persona, semente, tarefa, livro, fatos, chamadas)
        mensagem = {'role': 'assistant', 'content': ''}
        if isinstance(proposta, str):
            mensagem['content'] = proposta
        elif 'tools' not in pedido:
            mensagem['content'] = json.dumps(proposta, ensure_ascii=False)
        elif proposta['acao'] == 'concluir':
            mensagem['content'] = 'Já tenho o que preciso para responder.'
        else:
            funcao = {
                'index': 0,
                'name': proposta['acao'],
                'arguments': proposta['argumentos'],
            }
            mensagem['tool_calls'] = [{'type': 'function', 'function': funcao}]
        resposta = {'model': pedido['model'], 'message': mensagem, 'done': True}
        if self.registro is not None:
            self.registro.append((pedido, resposta))
        self.responder(200, resposta)

    def responder(self, status, objeto):
        corpo = json.dumps(objeto, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


def iniciar(porta=0, registro=None):
    """Sobe o serviço em segundo plano. Porta 0 pede uma porta livre ao sistema."""
    Servico.registro = registro
    servidor = ThreadingHTTPServer(('127.0.0.1', porta), Servico)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def dobrar(objeto):
    """JSON em linhas de até 84 colunas, para caber na tela e na página."""
    texto = json.dumps(objeto, ensure_ascii=False)
    return textwrap.fill(texto, 84, subsequent_indent='    ')


def main():
    from agente import executar, imprimir

    cli = argparse.ArgumentParser(
        description=__doc__.split('\n')[0], allow_abbrev=False
    )
    modos = cli.add_subparsers(dest='modo', required=True)
    servir = modos.add_parser('serve')
    servir.add_argument('--port', dest='porta', type=int, default=11435)
    rodar = modos.add_parser('run')
    rodar.add_argument('livro')
    rodar.add_argument('--persona', choices=PERSONAS, default='cuidadoso')
    rodar.add_argument(
        '--task', dest='tarefa', choices=('cobertura', 'estoque', 'retirada'),
        default='cobertura',
    )
    rodar.add_argument('--api', choices=('format', 'tools'), default='format')
    rodar.add_argument(
        '--messages', dest='mensagens', action='store_true', help='mostrar o HTTP'
    )
    opt = cli.parse_args()
    if opt.modo == 'serve':
        servidor = iniciar(opt.porta)
        print(f'Serviço de ensaio em 127.0.0.1:{opt.porta}. Control + C encerra.')
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            servidor.shutdown()
        return
    trocas = []
    servidor = iniciar(registro=trocas)
    decidir = com_ollama(
        f'ensaio:{opt.persona}', opt.api, servidor.server_port, timeout=5
    )
    dados = ler_catalogo(Path(__file__).with_name('feira.json'))
    r = executar(opt.tarefa, opt.livro, dados, decidir)
    servidor.shutdown()
    if opt.mensagens:
        for n, (pedido, resposta) in enumerate(trocas, 1):
            ultima = pedido['messages'][-1]
            print(
                f'--- rodada {n} · última mensagem enviada '
                f'({len(pedido["messages"])} no pedido)'
            )
            print(dobrar(ultima))
            print('--- resposta do serviço')
            print(dobrar(resposta['message']))
    imprimir(r)


if __name__ == '__main__':
    main()
