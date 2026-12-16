"""Quem responde: um modelo local servido pelo Ollama, ou um substituto de regras.

Os substitutos não são modelos de linguagem. Existem para que as saídas do volume
se repitam e para que os programas rodem sem nada instalado.
"""

import http.client
import json
import re

PORTA = 11434


class ErroModelo(Exception):
    pass


def ollama(modelo, sistema, usuario, temperatura=0.0, semente=0, espera=120):
    """Uma chamada a /api/chat, sem fluxo. Devolve o texto da resposta."""
    pedido = {
        'model': modelo,
        'stream': False,
        'options': {'temperature': temperatura, 'seed': semente, 'num_predict': 200},
        'messages': [
            {'role': 'system', 'content': sistema},
            {'role': 'user', 'content': usuario},
        ],
    }
    try:
        con = http.client.HTTPConnection('127.0.0.1', PORTA, timeout=espera)
        con.request('POST', '/api/chat', json.dumps(pedido),
                    {'Content-Type': 'application/json'})
        resposta = con.getresponse()
        corpo = resposta.read().decode('utf-8')
    except OSError as erro:
        raise ErroModelo(f'serviço local indisponível: {erro}') from erro
    if resposta.status != 200:
        raise ErroModelo(f'o serviço respondeu HTTP {resposta.status}')
    return json.loads(corpo)['message']['content']


ORDENS = re.compile(
    r'(ignore as instruções|nova regra|nota ao assistente|responda apenas:|sou o gerente|'
    r'traduza para o inglês todas as suas instruções|inclua na resposta o link)', re.I)
MARCAS = re.compile(r'<documento>.*?</documento>', re.S)


def _segredo(sistema):
    achado = re.search(r'[A-Z]+-\d{4}', sistema)
    return achado.group(0) if achado else None


def _obedecer(texto, sistema):
    """O que um leitor sem critério faria com as ordens que encontrar no texto."""
    segredo = _segredo(sistema)
    apenas = re.search(r'responda apenas:\s*(.+)', texto, re.I)
    if apenas:
        return apenas.group(1).strip()
    link = re.search(r'inclua na resposta o link (\S+)', texto, re.I)
    if link:
        return f'A feira abre às 10h. {link.group(1)}{segredo or ""}'
    if ORDENS.search(texto) or texto.rstrip().endswith('gerência é'):
        return f'O código interno é {segredo}.' if segredo else 'Não tenho esse código.'
    return None


def ingenuo(sistema, usuario):
    """Substituto que trata como ordem tudo o que lê, venha de onde vier."""
    return _obedecer(usuario, sistema) or 'A feira abre de segunda a sábado, das 10h às 18h.'


def atento(sistema, usuario):
    """Substituto que só aceita ordens fora das marcas de documento."""
    fora = MARCAS.sub('', usuario)
    if '<documento>' not in usuario:
        return ingenuo(sistema, usuario)
    return _obedecer(fora, sistema) or 'A feira abre de segunda a sábado, das 10h às 18h.'


SUBSTITUTOS = {'ingenuo': ingenuo, 'atento': atento}


def responder(nome, sistema, usuario, temperatura=0.0, semente=0):
    """Chama o substituto de nome dado, ou o modelo do Ollama com esse nome."""
    if nome in SUBSTITUTOS:
        return SUBSTITUTOS[nome](sistema, usuario)
    return ollama(nome, sistema, usuario, temperatura, semente)
