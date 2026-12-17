"""Árvore de classificação: os cortes são escolhidos pelo índice de Gini.

Execute: python3 arvore_classe.py show
"""

import argparse
from base import NOMES, carregar
from logistica import matriz, medidas, perda_de


def gini(positivos, n):
    p = positivos / n
    return 2 * p * (1 - p)


def melhor_corte(X, y, min_folha):
    """O corte que mais reduz o Gini médio dos dois grupos, ponderado pelo tamanho."""
    n, total = len(y), sum(y)
    melhor = (gini(total, n), None, None)
    for j in range(len(X[0])):
        ordem = sorted(range(n), key=lambda i: X[i][j])
        soma = 0
        for pos in range(1, n):
            soma += y[ordem[pos - 1]]
            a, b = X[ordem[pos - 1]][j], X[ordem[pos]][j]
            if a == b or pos < min_folha or n - pos < min_folha:
                continue
            g = (pos * gini(soma, pos) + (n - pos) * gini(total - soma, n - pos)) / n
            if g < melhor[0] - 1e-12:
                melhor = (g, j, (a + b) / 2)
    return melhor[1], melhor[2]


def crescer(X, y, profundidade, min_folha=5):
    """Uma folha guarda (atrasos, encomendas). Um nó, (coluna, limite, sim, não)."""
    if profundidade == 0 or len(y) < 2 * min_folha or sum(y) in (0, len(y)):
        return {'atrasos': sum(y), 'n': len(y)}
    j, limite = melhor_corte(X, y, min_folha)
    if j is None:
        return {'atrasos': sum(y), 'n': len(y)}
    ramos = []
    for qual in (True, False):
        lado = [(x, v) for x, v in zip(X, y) if (x[j] <= limite) == qual]
        ramos.append(crescer([x for x, _ in lado], [v for _, v in lado], profundidade - 1, min_folha))
    return (j, limite, ramos[0], ramos[1])


def probabilidade(no, x):
    while isinstance(no, tuple):
        no = no[2] if x[no[0]] <= no[1] else no[3]
    # Soma-se um atraso e um não atraso imaginários: nenhuma folha responde 0 ou 1.
    return (no['atrasos'] + 1) / (no['n'] + 2)


def folhas(no):
    return folhas(no[2]) + folhas(no[3]) if isinstance(no, tuple) else 1


def mostrar(no, recuo=''):
    if not isinstance(no, tuple):
        print(f'{recuo}{no["atrasos"]} atrasos em {no["n"]}')
        return
    print(f'{recuo}{NOMES[no[0]]} <= {no[1]:g}?')
    print(f'{recuo}  sim:')
    mostrar(no[2], recuo + '    ')
    print(f'{recuo}  não:')
    mostrar(no[3], recuo + '    ')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('show', 'depth'))
    (Xt, yt), (Xv, yv), _ = carregar(classe=True, escalar=False)
    if cli.parse_args().modo == 'show':
        print(f'antes de dividir | {sum(yt)} atrasos em {len(yt)} | Gini {gini(sum(yt), len(yt)):.4f}')
        mostrar(crescer(Xt, yt, 2))
        return
    print('profundidade | folhas | loss no treino | loss na validação | F1 na validação')
    for p in (1, 2, 3, 4, 6, 10):
        no = crescer(Xt, yt, p, 1)
        pt, pv = [probabilidade(no, x) for x in Xt], [probabilidade(no, x) for x in Xv]
        f1 = medidas(*matriz(pv, yv))[3]
        print(f'{p} | {folhas(no)} | {perda_de(pt, yt):.4f} | {perda_de(pv, yv):.4f} | {f1:.4f}')


if __name__ == '__main__':
    main()
