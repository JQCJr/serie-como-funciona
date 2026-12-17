"""Etapa 4 · Agente: escolher a ferramenta, chamar, responder com a fonte.

Execute: python3 agente.py run P01
         python3 agente.py eval --local http://127.0.0.1:8080/v1 --model NOME
Com --local, um modelo de linguagem num servidor do Mac escolhe a ferramenta.
"""

import argparse
import json
import re
import textwrap

from busca import buscar
from comum import RAIZ, atrasou, ler_csv
from modelo import prever

NUMEROS = {'um': 1, 'uma': 1, 'dois': 2, 'duas': 2, 'três': 3, 'quatro': 4}


def ler_catalogo():
    return json.loads((RAIZ / 'catalogo.json').read_text(encoding='utf-8'))


def ler_pedidos():
    linhas = (RAIZ / 'pedidos.tsv').read_text(encoding='utf-8').splitlines()[1:]
    return [dict(zip(('id', 'texto', 'ferramenta', 'esperado'), l.split('\t'))) for l in linhas]


# ---- as três ferramentas ----

def reservar(codigo, quantidade, aprovado=False):
    """Ação com efeito. Sem aprovação, só prepara o rascunho."""
    livro = ler_catalogo().get(codigo)
    if livro is None:
        return {'decisao': 'recusada', 'motivo': f'título {codigo} não existe'}
    if quantidade is None:
        return {'decisao': 'recusada', 'motivo': 'quantidade não reconhecida'}
    if quantidade > 2:
        return {'decisao': 'recusada', 'motivo': 'o REG-2 limita a dois exemplares por título'}
    if quantidade > livro['estoque']:
        return {'decisao': 'recusada', 'motivo': f'estoque de {livro["estoque"]}'}
    estado = 'registrada' if aprovado else 'rascunho, aguarda aprovação'
    return {'decisao': estado, 'titulo': livro['titulo'], 'quantidade': quantidade}


# ---- o motor de regras: decide pela forma do pedido ----

def planejar(texto):
    """Devolve (ferramenta, argumentos). Nenhum modelo de linguagem decide aqui."""
    pedido = re.search(r'\bE\d{3}\b', texto)
    if pedido:
        return 'prever', {'id_pedido': pedido.group(0)}
    if re.match(r'(Reserve|Quero reservar)\b', texto):
        catalogo = ler_catalogo()
        codigo = next((c for c, l in catalogo.items() if l['titulo'] in texto), None)
        palavra = re.search(r'\b(um|uma|dois|duas|três|quatro)\b', texto)
        quantidade = NUMEROS[palavra.group(1)] if palavra else None
        return 'reservar', {'codigo': codigo, 'quantidade': quantidade}
    return 'buscar', {'pergunta': texto}


LOCAL = {}  # com --local: o mesmo contrato, com um modelo de linguagem local
INSTRUCAO = (
    'Você escolhe a ferramenta para o pedido de um cliente da feira de livros. '
    'Responda só com um objeto JSON com quatro campos: "ferramenta", que vale '
    '"prever" se o pedido traz um código de encomenda como E123, "reservar" se o '
    'cliente quer reservar um livro, e "buscar" nos outros casos; "id_pedido", o '
    'código ou null; "titulo", o título do livro ou null; "quantidade", um número '
    'ou null.')


def planejar_local(texto):
    """Devolve (ferramenta, argumentos), como planejar. Uma resposta que não é o
    JSON pedido vira busca: a ferramenta sem efeito."""
    import urllib.request
    pedido = {'model': LOCAL['modelo'], 'temperature': 0, 'max_tokens': 80,
              'messages': [{'role': 'system', 'content': INSTRUCAO},
                           {'role': 'user', 'content': texto}]}
    req = urllib.request.Request(LOCAL['url'].rstrip('/') + '/chat/completions',
                                 json.dumps(pedido).encode('utf-8'),
                                 {'Content-Type': 'application/json'})
    sem_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with sem_proxy.open(req, timeout=600) as r:
        texto_modelo = json.loads(r.read())['choices'][0]['message']['content']
    achado = re.search(r'\{.*\}', texto_modelo, re.S)
    try:
        plano = json.loads(achado.group(0)) if achado else {}
    except ValueError:
        plano = {}
    ferramenta = plano.get('ferramenta') if isinstance(plano, dict) else None
    if ferramenta == 'prever' and plano.get('id_pedido'):
        return 'prever', {'id_pedido': str(plano['id_pedido'])}
    if ferramenta == 'reservar':
        titulo = str(plano.get('titulo') or '').lower()
        codigo = next((c for c, l in ler_catalogo().items()
                       if titulo and l['titulo'].lower() == titulo), None)
        quantidade = plano.get('quantidade')
        return 'reservar', {'codigo': codigo,
                            'quantidade': quantidade if isinstance(quantidade, int) else None}
    return 'buscar', {'pergunta': texto}


def responder(ferramenta, resultado):
    if ferramenta == 'buscar':
        if not resultado:                      # nenhum trecho com as palavras do pedido
            return 'Não encontrei um trecho que responda.', []
        t = resultado[0]
        return f'Segundo {t["id"]}: {t["texto"].split(". ")[0].rstrip(".")}.', [t['id']]
    if ferramenta == 'prever':
        if 'erro' in resultado:
            return resultado['erro'] + '.', []
        aviso = 'avisar o cliente' if resultado['aviso'] else 'sem aviso'
        p = f'{resultado["probabilidade"]:.2f}'.replace('.', ',')
        return f'Probabilidade de atraso {p}: {aviso}.', []
    if resultado['decisao'] == 'recusada':
        return f'Não posso reservar: {resultado["motivo"]}.', []
    return f'Reserva de {resultado["quantidade"]} de {resultado["titulo"]}: ' \
           f'{resultado["decisao"]}.', []


def executar(texto, aprovado=False, mostrar=False):
    ferramenta, args = (planejar_local if LOCAL else planejar)(texto)
    if ferramenta == 'buscar':
        resultado = buscar(args['pergunta'])
    elif ferramenta == 'prever':
        resultado = prever(args['id_pedido'])
    elif args['codigo'] is None:
        resultado = {'decisao': 'recusada', 'motivo': 'título não encontrado no pedido'}
    else:
        resultado = reservar(args['codigo'], args['quantidade'], aprovado)
    resposta, fontes = responder(ferramenta, resultado)
    if mostrar:
        print('pedido |', texto)
        argumentos = ', '.join(f'{k} = {v}' for k, v in args.items())
        mostrar_linha('1 · plano', f'{ferramenta} | {argumentos}')
        if ferramenta == 'buscar':
            texto2 = ', '.join(f'{t["id"]} {t["pontos"]}' for t in resultado)
        else:
            texto2 = ' | '.join(f'{k} = {v}' for k, v in resultado.items())
        mostrar_linha('2 · resultado', texto2)
        mostrar_linha('3 · resposta', resposta)
    return ferramenta, resultado, resposta, fontes


def mostrar_linha(rotulo, texto):
    print(textwrap.fill(f'{rotulo} | {texto}', 78, subsequent_indent='    '))


def certo(p, ferramenta, resultado, fontes):
    """Confere a ferramenta e o resultado contra o gabarito do pedido."""
    if ferramenta != p['ferramenta']:
        return False
    if ferramenta == 'buscar':
        return bool(set(p['esperado'].split(',')) & set(fontes))
    if ferramenta == 'prever':
        real = atrasou(next(r for r in ler_csv('encomendas.csv')
                            if r['id_pedido'] == resultado['pedido']))
        return resultado['aviso'] == bool(real)
    return resultado['decisao'].startswith(p['esperado'])


def avaliar():
    print('pedido | ferramenta | esperado | resposta | certo')
    acertos = 0
    for p in ler_pedidos():
        ferramenta, resultado, resposta, fontes = executar(p['texto'])
        ok = certo(p, ferramenta, resultado, fontes)
        acertos += ok
        marca = 'sim' if ok else 'não'
        print(f'{p["id"]} | {ferramenta} | {p["esperado"]} | {resposta[:46]} | {marca}')
    print(f'certos | {acertos} de {len(ler_pedidos())}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['run', 'eval'])
    ap.add_argument('pedido', nargs='?', default='P01')
    ap.add_argument('--approve', action='store_true', help='aprova a ação, se houver')
    ap.add_argument('--local', metavar='URL', help='servidor no formato de chat da OpenAI')
    ap.add_argument('--model', default='qwen2.5-0.5b-instruct')
    a = ap.parse_args()
    if a.local:
        LOCAL.update(url=a.local, modelo=a.model)
    if a.mode == 'eval':
        avaliar()
    else:
        p = next(p for p in ler_pedidos() if p['id'] == a.pedido)
        executar(p['texto'], a.approve, mostrar=True)
