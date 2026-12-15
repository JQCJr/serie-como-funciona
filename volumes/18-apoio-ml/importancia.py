"""Importância por permutação: quanto o erro sobe quando uma coluna é embaralhada.

Execute: python3 importancia.py
"""

import random
from statistics import mean
import arvore
import linear
from base import NOMES, SEMENTE, carregar, mae


def importancias(prever, X, y, repeticoes=20):
    """Embaralha uma coluna por vez na validação e mede a piora média do MAE."""
    sorteio = random.Random(SEMENTE)
    base = mae([prever(x) for x in X], y)
    piora = []
    for j in range(len(X[0])):
        erros = []
        for _ in range(repeticoes):
            coluna = [x[j] for x in X]
            sorteio.shuffle(coluna)
            trocado = [x[:j] + [c] + x[j + 1:] for x, c in zip(X, coluna)]
            erros.append(mae([prever(x) for x in trocado], y))
        piora.append(mean(erros) - base)
    return base, piora


if __name__ == '__main__':
    (Xt, yt), (Xv, yv), _ = carregar()
    (Bt, _), (Bv, _), _ = carregar(escalar=False)
    w = linear.ajustar_exato(Xt, yt)
    no = arvore.crescer(Bt, yt, 4, 1)
    base_l, piora_l = importancias(lambda x: linear.prever(w, x), Xv, yv)
    base_a, piora_a = importancias(lambda x: arvore.prever(no, x), Bv, yv)
    print(f'MAE na validação | regressão linear {base_l:.4f} | árvore {base_a:.4f}')
    print('coluna embaralhada | piora na regressão linear | piora na árvore')
    for nome, a, b in zip(NOMES, piora_l, piora_a):
        print(f'{nome} | {a:+.4f} | {b:+.4f}')
