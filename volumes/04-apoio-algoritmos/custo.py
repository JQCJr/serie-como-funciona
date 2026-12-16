"""Parte II. Como o custo cresce com o tamanho, em contas e em segundos.

Uso:
  python3 custo.py grow
  python3 custo.py append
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


def crescer(n, nova_capacidade):
    """Uma lista que guarda os itens num bloco de tamanho fixo. Quando o
    bloco enche, reserva um maior e copia tudo para ele. Devolve as cópias
    e as trocas de bloco."""
    capacidade = tamanho = copias = trocas = 0
    for _ in range(n):
        if tamanho == capacidade:
            copias += tamanho
            trocas += 1
            capacidade = nova_capacidade(tamanho + 1)
        tamanho += 1
    return copias, trocas


def append():
    """O custo de n appends com três regras de crescimento do bloco."""
    regras = [
        ('um lugar a mais', lambda m: m),
        ('o dobro', lambda m: max(1, 2 * (m - 1))),
        ('a regra do CPython', lambda m: (m + (m >> 3) + 6) & ~3),
    ]
    print('appends | regra | trocas de bloco | itens copiados | '
          'cópias por append')
    for n in (1000, 20000):
        for nome, regra in regras:
            copias, trocas = crescer(n, regra)
            print(f'{n} | {nome} | {trocas} | {copias} | {copias / n:.2f}')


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
    elif cmd == 'append':
        append()
    elif cmd == 'time':
        time_()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
