"""O cliente HTTP: o mesmo pedido vai ao simulador local ou à API de um fornecedor.

Uso: python3 cliente.py show [--model sim-pequeno]
Com --real, o pedido vai à API da Anthropic, com a chave da variável
ANTHROPIC_API_KEY. Cada pedido real custa dinheiro.
Com --local URL, vai a um servidor no seu Mac, no formato de chat da OpenAI:
http://127.0.0.1:11434/v1 no Ollama, http://127.0.0.1:8080/v1 nos outros.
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
LOCAL = {}  # {'url': ...} depois de usar_local


def usar_local(base):
    """Daqui em diante, os pedidos sem --real vão ao servidor local em base."""
    LOCAL['url'] = base.rstrip('/')


def chamar_local(pedido):
    """O pedido traduzido para o formato de chat da OpenAI, e a resposta traduzida
    de volta para o formato da Messages API, que o resto do laboratório lê."""
    corpo = {
        'model': pedido['model'],
        'max_tokens': pedido['max_tokens'],
        'temperature': pedido['temperature'],
        'messages': [{'role': 'system', 'content': pedido['system']}]
        + pedido['messages'],
    }
    if 'output_config' in pedido:
        esquema = pedido['output_config']['format']['schema']
        corpo['response_format'] = {
            'type': 'json_schema',
            'json_schema': {'name': 'resposta', 'schema': esquema},
        }
    req = urllib.request.Request(
        LOCAL['url'] + '/chat/completions',
        json.dumps(corpo).encode('utf-8'),
        {'content-type': 'application/json'},
        method='POST',
    )
    sem_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    inicio = time.perf_counter()
    with sem_proxy.open(req, timeout=600) as r:
        o = json.loads(r.read())
    ms = round((time.perf_counter() - inicio) * 1000)
    escolha = o['choices'][0]
    return {
        'model': o.get('model', pedido['model']),
        'content': [{'type': 'text', 'text': escolha['message']['content'] or ''}],
        'stop_reason': (
            'max_tokens' if escolha['finish_reason'] == 'length' else 'end_turn'
        ),
        'usage': {
            'input_tokens': o['usage']['prompt_tokens'],
            'output_tokens': o['usage']['completion_tokens'],
        },
    }, ms


def url_simulador():
    """Sobe o simulador numa porta livre, uma vez por processo."""
    if 'url' not in _servico:
        srv = simulador.servir(0)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        _servico['url'] = f'http://127.0.0.1:{srv.server_port}/v1/messages'
    return _servico['url']


def pedacos_local(pedido):
    """O mesmo pedido, com "stream": true: devolve os pedaços do texto à medida
    que o servidor local os manda, em server-sent events."""
    corpo = {
        'model': pedido['model'],
        'max_tokens': pedido['max_tokens'],
        'temperature': pedido['temperature'],
        'stream': True,
        'messages': [{'role': 'system', 'content': pedido['system']}]
        + pedido['messages'],
    }
    req = urllib.request.Request(
        LOCAL['url'] + '/chat/completions',
        json.dumps(corpo).encode('utf-8'),
        {'content-type': 'application/json'},
        method='POST',
    )
    sem_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with sem_proxy.open(req, timeout=600) as r:
        for linha in r:
            linha = linha.decode('utf-8').strip()
            if not linha.startswith('data: ') or linha == 'data: [DONE]':
                continue
            delta = json.loads(linha[6:])['choices'][0]['delta']
            if delta.get('content'):
                yield delta['content']


def chamar(pedido, real=False, tentativas=3):
    """Envia o pedido e devolve (resposta, milissegundos). Repete depois de uma
    espera quando o serviço responde 429 ou 529, os erros de limite e de
    sobrecarga."""
    if LOCAL and not real:
        return chamar_local(pedido)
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
    ap.add_argument('--local', metavar='URL')
    a = ap.parse_args()
    if a.local:
        usar_local(a.local)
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
