"""Parte III. Uma função que chama a si mesma: o caso-base, a pilha de
chamadas e o limite do Python.

Uso:
  python3 recursao.py trace
  python3 recursao.py depth
"""

import sys

import ordenar


def soma(vendas):
    """A soma de uma lista: o primeiro item mais a soma do resto."""
    if not vendas:                       # caso-base: a lista vazia soma 0
        return 0
    return vendas[0] + soma(vendas[1:])  # passo: um problema menor


def soma_com_rastro(vendas, rastro, nivel=0):
    """A mesma soma, anotando cada chamada e cada volta."""
    rastro.append('  ' * nivel + f'soma({vendas})')
    if not vendas:
        rastro[-1] += ' → 0, caso-base'
        return 0
    total = vendas[0] + soma_com_rastro(vendas[1:], rastro, nivel + 1)
    rastro.append('  ' * nivel + f'← {total}')
    return total


def trace():
    rastro = []
    total = soma_com_rastro([230, 105, 41], rastro)
    assert total == soma([230, 105, 41])
    print('\n'.join(rastro))
    print('resultado |', total)


def profundidade(itens, nivel=1):
    """Quantas chamadas da intercalação ficam abertas ao mesmo tempo,
    no pior ponto."""
    if len(itens) <= 1:
        return nivel
    meio = len(itens) // 2
    return max(profundidade(itens[:meio], nivel + 1),
               profundidade(itens[meio:], nivel + 1))


def chamadas(n):
    """Quantas vezes a intercalação chama a si mesma para n itens."""
    return 1 if n <= 1 else 1 + chamadas(n // 2) + chamadas(n - n // 2)


def depth():
    print('intercalação | chamadas ao todo | '
          'abertas ao mesmo tempo, no máximo')
    for n in (8, 1000, 20000):
        itens = list(range(n))
        assert ordenar.intercalacao(itens)[0] == itens
        print(f'{n} títulos | {chamadas(n)} | {profundidade(itens)}')
    print('limite de chamadas abertas do Python |', sys.getrecursionlimit())
    for n in (500, 5000):
        try:
            soma(list(range(n)))
            fim = 'ok'
        except RecursionError:
            fim = 'RecursionError'
        print(f'soma recursiva de {n} itens | '
              f'{n + 1} chamadas abertas | {fim}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'trace':
        trace()
    elif cmd == 'depth':
        depth()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
