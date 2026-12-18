"""Parte III. Achar um título pelo código: busca linear e busca binária.

Uso:
  python3 busca.py linear L58263
  python3 busca.py binary L58263
  python3 busca.py missing
  python3 busca.py range 30 35
"""

import bisect
import math
import sys

import catalogo


def busca_linear(livros, codigo):
    """Olha um título de cada vez, na ordem de chegada."""
    comparacoes = 0
    for i, t in enumerate(livros):
        comparacoes += 1
        if t['codigo'] == codigo:
            return i, comparacoes
    return None, comparacoes


def busca_binaria(codigos, codigo):
    """codigos está em ordem. Cada comparação descarta metade do que resta."""
    ini, fim, comparacoes = 0, len(codigos) - 1, 0
    while ini <= fim:
        meio = (ini + fim) // 2
        comparacoes += 1
        if codigos[meio] == codigo:
            return meio, comparacoes
        if codigos[meio] < codigo:
            ini = meio + 1
        else:
            fim = meio - 1
    return None, comparacoes


def linear(codigo):
    livros = catalogo.gerar()
    i, c = busca_linear(livros, codigo)
    if i is None:
        print(codigo, '| não está no catálogo |', c, 'comparações')
        return
    print(catalogo.linha(livros[i]))
    print('posição na ordem de chegada |', i + 1, '|', c, 'comparações')


def binary(codigo):
    livros = sorted(catalogo.gerar(), key=lambda t: t['codigo'])
    codigos = [t['codigo'] for t in livros]
    i, c = busca_binaria(codigos, codigo)
    if i is None:
        print(codigo, '| não está no catálogo |', c, 'comparações')
        return
    print(catalogo.linha(livros[i]))
    print('posição na ordem dos códigos |', i + 1, '|', c, 'comparações')


def missing():
    """Códigos que existem e mil que não existem: a média das duas buscas."""
    livros = catalogo.gerar()
    codigos = sorted(t['codigo'] for t in livros)
    todos = set(codigos)
    presentes = codigos[::20]
    # candidatos espaçados de 37 em 37 até juntar mil que o catálogo não tem
    ausentes = [f'L{k}' for k in range(10001, 99999, 37) if f'L{k}' not in todos]
    ausentes = ausentes[:1000]
    print(f'consultas | {len(presentes)} presentes | {len(ausentes)} ausentes')
    print('busca | código presente | código ausente')
    for nome, f, base in (('linear', busca_linear, livros),
                          ('binária', busca_binaria, codigos)):
        medias = []
        for grupo in (presentes, ausentes):
            soma = sum(f(base, c)[1] for c in grupo)
            medias.append(soma / len(grupo))
        print(f'{nome} | {medias[0]:.1f} | {medias[1]:.1f}')
    print(f'títulos | {len(livros)} | log2 de {len(livros)} | '
          f'{math.log2(len(livros)):.2f}')


def faixa(minimo, maximo):
    """Os títulos com preço entre minimo e maximo, com bisect."""
    livros = sorted(catalogo.gerar(), key=lambda t: t['preco'])
    precos = [t['preco'] for t in livros]
    ini = bisect.bisect_left(precos, minimo)
    fim = bisect.bisect_right(precos, maximo)
    print(f'preço de {minimo:.2f} a {maximo:.2f} | {fim - ini} títulos')
    print(f'posições na lista ordenada | {ini + 1} a {fim}')
    print('os três primeiros:')
    for t in livros[ini:min(fim, ini + 3)]:
        print(' ', catalogo.linha(t))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'linear':
        linear(sys.argv[2])
    elif cmd == 'binary':
        binary(sys.argv[2])
    elif cmd == 'missing':
        missing()
    elif cmd == 'range':
        faixa(float(sys.argv[2]), float(sys.argv[3]))
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
