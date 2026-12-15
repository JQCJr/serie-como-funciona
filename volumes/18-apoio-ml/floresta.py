"""Floresta aleatória: a média de muitas árvores treinadas em sorteios das linhas.

Execute: python3 floresta.py trees
"""

import argparse
import random
from statistics import mean
from arvore import crescer, prever
from base import SEMENTE, carregar, mae


def plantar(X, y, quantas_arvores, profundidade=14, colunas=3, semente=SEMENTE):
    """Cada árvore vê um sorteio com reposição e, em cada nó, parte das colunas."""
    sorteio = random.Random(semente)
    floresta = []
    for _ in range(quantas_arvores):
        escolha = [sorteio.randrange(len(y)) for _ in y]
        Xs, ys = [X[i] for i in escolha], [y[i] for i in escolha]
        floresta.append(crescer(Xs, ys, profundidade, 1, sorteio, colunas))
    return floresta


def prever_floresta(floresta, x):
    return mean(prever(no, x) for no in floresta)


def medir(floresta, X, y):
    return mae([prever_floresta(floresta, x) for x in X], y)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('trees', 'seeds'))
    modo = cli.parse_args().modo
    (Xt, yt), (Xv, yv), _ = carregar(escalar=False)
    if modo == 'trees':
        floresta = plantar(Xt, yt, 100)
        print('árvores | MAE no treino | MAE na validação')
        for n in (1, 2, 5, 10, 25, 50, 100):
            parte = floresta[:n]
            print(f'{n} | {medir(parte, Xt, yt):.4f} | {medir(parte, Xv, yv):.4f}')
    else:
        print('semente | uma árvore funda | floresta de 50')
        for semente in (1, 2, 3, 4, 5):
            floresta = plantar(Xt, yt, 50, semente=semente)
            print(f'{semente} | {medir(floresta[:1], Xv, yv):.4f} | {medir(floresta, Xv, yv):.4f}')


if __name__ == '__main__':
    main()
