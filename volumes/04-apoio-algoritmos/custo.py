"""Parte II. Como o custo cresce com o tamanho, em contas e em segundos.

Uso:
  python3 custo.py grow
  python3 custo.py time
"""

import math
import sys
import time

import busca
import catalogo


def grow():
    """Quantos passos cada forma de crescimento dá para alguns tamanhos."""
    print('n | log2 n | n | n·log2 n | n²')
    for n in (10, 1000, 20000, 1000000):
        print(f'{n} | {math.log2(n):.1f} | {n} | {round(n * math.log2(n))} | '
              f'{n * n}')


def cronometrar(f, vezes):
    inicio = time.perf_counter()
    for _ in range(vezes):
        f()
    return (time.perf_counter() - inicio) / vezes


def time_():
    """Os mesmos passos, em segundos. Mudam de uma máquina para outra."""
    livros = catalogo.gerar()
    codigos = sorted(t['codigo'] for t in livros)
    lista, conjunto, alvo = list(codigos), set(codigos), codigos[-1]
    medidas = [
        ('busca linear, último código', lambda: alvo in lista, 200),
        ('busca binária', lambda: busca.busca_binaria(codigos, alvo), 20000),
        ('set', lambda: alvo in conjunto, 200000),
        ('sorted de 20.000 títulos',
         lambda: sorted(t['titulo'] for t in livros), 20),
    ]
    print('operação | microssegundos')
    for nome, f, vezes in medidas:
        print(f'{nome} | {cronometrar(f, vezes) * 1e6:.2f}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'grow':
        grow()
    elif cmd == 'time':
        time_()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
