"""Reforço de gradiente: árvores rasas somadas, cada uma corrigindo o erro das anteriores.

Execute: python3 reforco.py trees
"""

import argparse
from statistics import mean
from arvore import crescer, prever
from base import carregar, mae


def treinar(X, y, quantas=100, taxa=0.1, profundidade=2, min_folha=5):
    """Devolve a previsão inicial e a lista de árvores, na ordem em que entram."""
    inicio = mean(y)
    atual = [inicio] * len(y)
    arvores = []
    for _ in range(quantas):
        residuo = [v - p for v, p in zip(y, atual)]  # o que ainda falta explicar
        no = crescer(X, residuo, profundidade, min_folha)
        arvores.append(no)
        atual = [p + taxa * prever(no, x) for p, x in zip(atual, X)]
    return inicio, arvores


def prever_reforco(modelo, x, taxa=0.1, quantas=None):
    inicio, arvores = modelo
    return inicio + taxa * sum(prever(no, x) for no in arvores[:quantas])


def medir(modelo, X, y, taxa=0.1, quantas=None):
    return mae([prever_reforco(modelo, x, taxa, quantas) for x in X], y)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('trees', 'rate', 'steps'))
    modo = cli.parse_args().modo
    (Xt, yt), (Xv, yv), _ = carregar(escalar=False)
    if modo == 'trees':
        modelo = treinar(Xt, yt, 400)
        print('árvores | MAE no treino | MAE na validação')
        for n in (0, 1, 5, 10, 25, 50, 100, 200, 400):
            print(f'{n} | {medir(modelo, Xt, yt, quantas=n):.4f} | {medir(modelo, Xv, yv, quantas=n):.4f}')
    elif modo == 'rate':
        print('taxa | árvores | MAE no treino | MAE na validação')
        for taxa, n in ((1.0, 10), (1.0, 100), (0.3, 100), (0.1, 100), (0.03, 100), (0.03, 400)):
            modelo = treinar(Xt, yt, n, taxa)
            print(f'{taxa} | {n} | {medir(modelo, Xt, yt, taxa):.4f} | {medir(modelo, Xv, yv, taxa):.4f}')
    else:
        inicio, arvores = treinar(Xt, yt, 3)
        x, y = Xt[2], yt[2]
        print(f'encomenda {x[:3]} | retirada em {y} dias')
        atual = inicio
        print(f'início | previsão {atual:.4f} | resíduo {y - atual:.4f}')
        for k, no in enumerate(arvores, 1):
            passo = prever(no, x)
            atual += 0.1 * passo
            print(f'árvore {k} | propõe {passo:.4f} | soma-se um décimo | previsão {atual:.4f}')


if __name__ == '__main__':
    main()
