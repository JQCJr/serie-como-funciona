"""O cliente HTTP: o mesmo pedido vai ao simulador local ou à API de um fornecedor.

Uso: python3 cliente.py show [--model sim-pequeno]
Com --real, o pedido vai à API da Anthropic, com a chave da variável
ANTHROPIC_API_KEY. Cada pedido real custa dinheiro.
"""

import argparse
import json
import os
import threading
import time
import urllib.error
import urllib.request

import simulador
from feira import mostrar

URL_REAL = 'https://api.anthropic.com/v1/messages'
VERSAO_API = '2023-06-01'
_servico = {}


def url_simulador():
    """Sobe o simulador numa porta livre, uma vez por processo."""
    if 'url' not in _servico:
        srv = simulador.servir(0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        _servico['url'] = f'http://127.0.0.1:{srv.server_port}/v1/messages'
    return _servico['url']


def chamar(pedido, real=False, tentativas=3):
    """Envia o pedido e devolve (resposta, milissegundos). Repete depois de uma
    espera quando o serviço responde 429 ou 529, os erros de limite e de
    sobrecarga."""
    cabecalhos = {'content-type': 'application/json'}
    if real:
        chave = os.environ.get('ANTHROPIC_API_KEY')
        if not chave:
            raise SystemExit('Falta a variável ANTHROPIC_API_KEY.')
        cabecalhos |= {'x-api-key': chave, 'anthropic-version': VERSAO_API}
        url = URL_REAL
        # a semente em metadata é só do simulador; a API real não a aceita
        pedido = {k: v for k, v in pedido.items() if k != 'metadata'}
    else:
        url = url_simulador()
    corpo = json.dumps(pedido).encode('utf-8')
    # o simulador é local: nenhum proxy configurado na máquina deve se meter
    sem_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    abrir = urllib.request.urlopen if real else sem_proxy.open
    for tentativa in range(tentativas):
        inicio = time.perf_counter()
        req = urllib.request.Request(url, corpo, cabecalhos, method='POST')
        try:
            with abrir(req, timeout=60) as r:
                resposta = json.loads(r.read())
                ms = r.headers.get('x-simulador-ms')
        except urllib.error.HTTPError as e:
            if e.code in (429, 529) and tentativa + 1 < tentativas:
                # espera o que o serviço pedir no retry-after, ou 1 s e depois 2 s
                espera = e.headers.get('retry-after')
                time.sleep(float(espera) if espera else 2**tentativa)
                continue
            raise SystemExit(f'Erro {e.code}: {e.read().decode()[:300]}')
        medido = (time.perf_counter() - inicio) * 1000
        return resposta, int(ms) if ms else round(medido)


def main():
    ap = argparse.ArgumentParser(description='Um pedido de exemplo')
    ap.add_argument('mode', choices=['show'])
    ap.add_argument('--model', default='sim-pequeno')
    ap.add_argument('--real', action='store_true')
    a = ap.parse_args()
    pedido = {
        'model': a.model,
        'max_tokens': 100,
        'temperature': 0,
        'system': 'Você é o assistente da feira.',
        'messages': [
            {
                'role': 'user',
                'content': (
                    'Contexto:\n[REG-1] Funcionamento: A feira abre de segunda a '
                    'sábado, das 10h às 18h. Aos domingos a feira não abre.\n\n'
                    'Pergunta: A feira abre no domingo?'
                ),
            }
        ],
    }
    print('pedido:')
    mostrar(json.dumps(pedido, ensure_ascii=False, indent=1))
    resposta, ms = chamar(pedido, real=a.real)
    print(f'resposta, em {ms} ms:')
    mostrar(json.dumps(resposta, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
