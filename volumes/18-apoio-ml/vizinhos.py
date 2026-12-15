"""k vizinhos mais próximos: prever pela média das encomendas mais parecidas.

Execute: python3 vizinhos.py k
"""

import argparse
from math import dist
from statistics import mean
from base import carregar, mae


def prever(Xt, yt, x, k):
    """Média do alvo das k linhas de treino mais próximas de x."""
    perto = sorted(range(len(Xt)), key=lambda i: round(dist(Xt[i], x), 9))[:k]
    return mean(yt[i] for i in perto)


def medir(Xt, yt, X, y, k):
    return mae([prever(Xt, yt, x, k) for x in X], y)


def modo_k(escalar=True):
    (Xt, yt), (Xv, yv), _ = carregar(escalar=escalar)
    print('k | MAE no treino | MAE na validação')
    for k in (1, 3, 5, 10, 20, 40, 80, 355):
        print(f'{k} | {medir(Xt, yt, Xt, yt, k):.4f} | {medir(Xt, yt, Xv, yv, k):.4f}')


def modo_escala():
    print('entradas | MAE na validação com k = 10')
    for nome, escalar in (('padronizadas', True), ('nas unidades originais', False)):
        (Xt, yt), (Xv, yv), _ = carregar(escalar=escalar)
        print(f'{nome} | {medir(Xt, yt, Xv, yv, 10):.4f}')
    (Xt, yt), (Xv, yv), _ = carregar(escalar=False)
    a, b = Xt[0], Xt[1]
    print('duas encomendas do treino, nas unidades originais')
    print('  ', a)
    print('  ', b)
    print(f'distância | {dist(a, b):.1f} | só pela coluna do preço | {abs(a[1] - b[1]):.1f}')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('k', 'scale'))
    if cli.parse_args().modo == 'k':
        modo_k()
    else:
        modo_escala()


if __name__ == '__main__':
    main()
