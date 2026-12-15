"""Árvore de regressão: perguntas de sim ou não escolhidas pelos dados.

Execute: python3 arvore.py show
"""

import argparse
from statistics import mean
from base import NOMES, carregar, mae


def melhor_corte(X, y, colunas, min_folha):
    """Procura a coluna e o limite que mais reduzem a soma dos erros quadráticos."""
    n, total, total2 = len(y), sum(y), sum(v * v for v in y)
    melhor = (total2 - total * total / n, None, None)  # erro sem dividir
    for j in colunas:
        ordem = sorted(range(n), key=lambda i: X[i][j])
        soma = soma2 = 0.0
        for pos in range(1, n):
            i = ordem[pos - 1]
            soma += y[i]
            soma2 += y[i] * y[i]
            a, b = X[i][j], X[ordem[pos]][j]
            if a == b or pos < min_folha or n - pos < min_folha:
                continue
            erro = (soma2 - soma * soma / pos) + (
                (total2 - soma2) - (total - soma) ** 2 / (n - pos)
            )
            if erro < melhor[0] - 1e-9:
                melhor = (erro, j, (a + b) / 2)
    return melhor[1], melhor[2]


def crescer(X, y, profundidade, min_folha=5, sorteio=None, quantas=None):
    """Devolve uma folha (um número) ou um nó (coluna, limite, esquerda, direita)."""
    if profundidade == 0 or len(y) < 2 * min_folha:
        return mean(y)
    colunas = range(len(X[0]))
    if sorteio:
        colunas = sorteio.sample(colunas, quantas)
    j, limite = melhor_corte(X, y, colunas, min_folha)
    if j is None:
        return mean(y)
    lado = [x[j] <= limite for x in X]
    ramos = []
    for qual in (True, False):
        Xr = [x for x, s in zip(X, lado) if s == qual]
        yr = [v for v, s in zip(y, lado) if s == qual]
        ramos.append(crescer(Xr, yr, profundidade - 1, min_folha, sorteio, quantas))
    return (j, limite, ramos[0], ramos[1])


def prever(no, x):
    while isinstance(no, tuple):
        j, limite, esquerda, direita = no
        no = esquerda if x[j] <= limite else direita
    return no


def folhas(no):
    return folhas(no[2]) + folhas(no[3]) if isinstance(no, tuple) else 1


def mostrar(no, recuo=''):
    if not isinstance(no, tuple):
        print(f'{recuo}prever {no:.2f}')
        return
    j, limite, esquerda, direita = no
    print(f'{recuo}{NOMES[j]} <= {limite:g}?')
    print(f'{recuo}  sim:')
    mostrar(esquerda, recuo + '    ')
    print(f'{recuo}  não:')
    mostrar(direita, recuo + '    ')


def medir(no, X, y):
    return mae([prever(no, x) for x in X], y)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('show', 'depth', 'leaf'))
    modo = cli.parse_args().modo
    # A árvore compara cada coluna com um limite: não precisa de padronização.
    (Xt, yt), (Xv, yv), _ = carregar(escalar=False)
    if modo == 'show':
        no = crescer(Xt, yt, 2)
        mostrar(no)
        print(f'MAE | treino {medir(no, Xt, yt):.4f} | validação {medir(no, Xv, yv):.4f}')
    elif modo == 'depth':
        print('profundidade | folhas | MAE no treino | MAE na validação')
        for p in (1, 2, 3, 4, 5, 6, 8, 10, 14):
            no = crescer(Xt, yt, p, min_folha=1)
            print(f'{p} | {folhas(no)} | {medir(no, Xt, yt):.4f} | {medir(no, Xv, yv):.4f}')
    else:
        print('mínimo por folha | folhas | MAE no treino | MAE na validação')
        for m in (1, 2, 5, 10, 20, 40):
            no = crescer(Xt, yt, 14, min_folha=m)
            print(f'{m} | {folhas(no)} | {medir(no, Xt, yt):.4f} | {medir(no, Xv, yv):.4f}')


if __name__ == '__main__':
    main()
