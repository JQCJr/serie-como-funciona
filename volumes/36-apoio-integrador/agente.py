"""Etapa 4 · Agente: escolher a ferramenta, chamar, responder com a fonte.

Execute: python3 agente.py run P01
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


def responder(ferramenta, resultado):
    if ferramenta == 'buscar':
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
    ferramenta, args = planejar(texto)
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
    a = ap.parse_args()
    if a.mode == 'eval':
        avaliar()
    else:
        p = next(p for p in ler_pedidos() if p['id'] == a.pedido)
        executar(p['texto'], a.approve, mostrar=True)
