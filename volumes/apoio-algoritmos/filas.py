"""Parte V. Pilha, fila e heap.

Uso:
  python3 filas.py stack
  python3 filas.py queue
  python3 filas.py top
  python3 filas.py priority
"""

import heapq
import random
import re
import sys
from collections import deque

import catalogo


def tags_em_ordem(html):
    """Confere se cada tag fecha na ordem inversa da que abriu: uma pilha."""
    pilha = []
    for barra, nome in re.findall(r'<(/?)(\w+)[^>]*>', html):
        if not barra:
            pilha.append(nome)
        elif not pilha or pilha.pop() != nome:
            return False, f'</{nome}> fecha o que não abriu por último'
    if pilha:
        return False, f'<{pilha[-1]}> ficou aberta'
    return True, 'ok'


def stack():
    fichas = [
        '<ul><li><b>Chuva e vento</b></li><li>Porto e mapa</li></ul>',
        '<ul><li><b>Chuva e vento</li></b></ul>',
        '<p>Feira de domingo <i>e de sábado</p>',
    ]
    for f in fichas:
        ok, motivo = tags_em_ordem(f)
        print(f'{"certa" if ok else "errada":7s}| {motivo} | {f}')


def queue():
    """20.000 pedidos chegam e são atendidos na mesma ordem."""
    pedidos = [t['codigo'] for t in catalogo.gerar()]
    lista, movidos = list(pedidos), 0
    while lista:
        movidos += len(lista) - 1  # pop(0) puxa todos os outros uma casa
        lista.pop(0)
    fila = deque(pedidos)
    primeiros = [fila.popleft() for _ in range(3)]
    print('primeiros atendidos |', ' '.join(primeiros))
    print('pedidos |', len(pedidos))
    print('list.pop(0) | itens deslocados', movidos)
    print('deque.popleft() | itens deslocados 0')


class Vendas:
    """Um título comparado pelas vendas, que conta as comparações."""
    vezes = 0

    def __init__(self, t):
        self.t = t

    def __lt__(self, outro):
        Vendas.vezes += 1
        return (self.t['vendas'], self.t['codigo']) < \
            (outro.t['vendas'], outro.t['codigo'])


def subir(h, i):
    while i > 0 and h[i] < h[(i - 1) // 2]:
        h[i], h[(i - 1) // 2] = h[(i - 1) // 2], h[i]
        i = (i - 1) // 2


def descer(h, i):
    while True:
        menor, e, d = i, 2 * i + 1, 2 * i + 2
        if e < len(h) and h[e] < h[menor]:
            menor = e
        if d < len(h) and h[d] < h[menor]:
            menor = d
        if menor == i:
            return
        h[i], h[menor] = h[menor], h[i]
        i = menor


def maiores(itens, k):
    """Os k maiores com um heap de k itens: no topo, o menor dos k."""
    h = []
    for x in itens:
        if len(h) < k:
            h.append(x)
            subir(h, len(h) - 1)
        elif h[0] < x:
            h[0] = x
            descer(h, 0)
    return sorted(h, reverse=True)


def top():
    livros = catalogo.gerar()
    Vendas.vezes = 0
    dez = maiores([Vendas(t) for t in livros], 10)
    print('os 10 mais vendidos:')
    for v in dez[:5]:
        print(' ', catalogo.linha(v.t))
    print('  ...')
    print('comparações com o heap de 10 |', Vendas.vezes)
    ref = heapq.nlargest(10, livros, key=lambda t: (t['vendas'], t['codigo']))
    print('mesmo resultado do heapq.nlargest |', [v.t for v in dez] == ref)


def priority():
    """60 encomendas, uma pronta por hora. Atender na ordem de chegada ou
    pelo prazo mais curto?"""
    r = random.Random(11)
    livros = catalogo.gerar()
    encomendas = [(int(r.random() * 40), 2 + int(r.random() * 70),
                   livros[int(r.random() * len(livros))]['codigo'])
                  for _ in range(60)]
    encomendas.sort()  # (hora de chegada, horas de prazo, código)
    print('ordem | atrasadas | horas de atraso somadas')
    for nome in ('chegada', 'prazo'):
        hora, pendentes, i, atrasadas, horas = 0, [], 0, 0, 0
        while i < len(encomendas) or pendentes:
            while i < len(encomendas) and encomendas[i][0] <= hora:
                chegada, prazo, cod = encomendas[i]
                chave = chegada if nome == 'chegada' else chegada + prazo
                heapq.heappush(pendentes, (chave, i, chegada + prazo))
                i += 1
            if not pendentes:
                hora = encomendas[i][0]
                continue
            _, _, limite = heapq.heappop(pendentes)
            hora += 1
            if hora > limite:
                atrasadas += 1
                horas += hora - limite
        print(f'{nome} | {atrasadas} | {horas}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    funcs = {'stack': stack, 'queue': queue, 'top': top, 'priority': priority}
    if cmd in funcs:
        funcs[cmd]()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
