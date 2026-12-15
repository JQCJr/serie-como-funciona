"""Regressão linear: uma variável, descida do gradiente, solução exata e ridge.

Execute: python3 linear.py one
"""

import argparse
import random
from statistics import mean
from base import NOMES, SEMENTE, carregar, mae, rmse


def prever(w, x):
    """w[0] é o termo constante; os demais weights multiplicam as entradas."""
    return w[0] + sum(p * v for p, v in zip(w[1:], x))


def perda(w, X, y):
    """Metade do erro quadrático médio."""
    return sum((prever(w, x) - v) ** 2 for x, v in zip(X, y)) / (2 * len(y))


def gradiente(w, X, y):
    g = [0.0] * len(w)
    for x, v in zip(X, y):
        erro = prever(w, x) - v
        g[0] += erro
        for j, xj in enumerate(x):
            g[j + 1] += erro * xj
    return [gj / len(y) for gj in g]


def ajustar_gd(X, y, taxa=0.1, passos=500, anotar=None):
    """Gradient descent com todas as linhas a cada passo."""
    w = [0.0] * (len(X[0]) + 1)
    for passo in range(1, passos + 1):
        g = gradiente(w, X, y)
        w = [wj - taxa * gj for wj, gj in zip(w, g)]
        if anotar and passo in anotar:
            anotar[passo] = perda(w, X, y)
    return w


def resolver(A, b):
    """Resolve A w = b por eliminação de Gauss com troca de linhas."""
    n = len(b)
    M = [linha[:] + [b[i]] for i, linha in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        M[c], M[p] = M[p], M[c]
        for i in range(c + 1, n):
            f = M[i][c] / M[c][c]
            for j in range(c, n + 1):
                M[i][j] -= f * M[c][j]
    w = [0.0] * n
    for i in reversed(range(n)):
        w[i] = (M[i][n] - sum(M[i][j] * w[j] for j in range(i + 1, n))) / M[i][i]
    return w


def ajustar_exato(X, y, lam=0.0):
    """Equações normais. Com lam > 0, ridge: o termo constante não é penalizado."""
    Z = [[1.0] + x for x in X]
    n, d = len(Z), len(Z[0])
    A = [[sum(z[i] * z[j] for z in Z) / n for j in range(d)] for i in range(d)]
    b = [sum(z[i] * v for z, v in zip(Z, y)) / n for i in range(d)]
    for i in range(1, d):
        A[i][i] += lam
    return resolver(A, b)


def medir(w, X, y):
    previsto = [prever(w, x) for x in X]
    return mae(previsto, y), rmse(previsto, y)


def uma(Xt, yt, Xv, yv):
    x, xv = [r[0] for r in Xt], [r[0] for r in Xv]
    mx, my = mean(x), mean(yt)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, yt))
    sxx = sum((a - mx) ** 2 for a in x)
    a = sxy / sxx
    b = my - a * mx
    print(f'inclinação {a:.4f} | termo constante {b:.4f}')
    for nome, xs, ys in (('treino', x, yt), ('validação', xv, yv)):
        previsto = [b + a * v for v in xs]
        print(f'{nome} | MAE {mae(previsto, ys):.4f} | RMSE {rmse(previsto, ys):.4f}')
    media = [my] * len(yv)
    print(f'média do treino na validação | MAE {mae(media, yv):.4f} | RMSE {rmse(media, yv):.4f}')


def descida(Xt, yt, Xv, yv):
    X1 = [[r[0]] for r in Xt]
    marcos = (1, 2, 5, 10, 20, 50, 100)
    print('passo | ' + ' | '.join(f'taxa {t}' for t in (0.01, 0.1, 1.0, 2.1)))
    notas = []
    for taxa in (0.01, 0.1, 1.0, 2.1):
        anotar = dict.fromkeys(marcos)
        ajustar_gd(X1, yt, taxa, 100, anotar)
        notas.append(anotar)
    for passo in marcos:
        print(f'{passo} | ' + ' | '.join(f'{n[passo]:.4f}' for n in notas))
    w = ajustar_gd(X1, yt, 0.1, 500)
    print(f'depois de 500 passos com taxa 0.1 | w0 {w[0]:.4f} | w1 {w[1]:.4f}')


def varias(Xt, yt, Xv, yv):
    exato = ajustar_exato(Xt, yt)
    gd = ajustar_gd(Xt, yt, 0.1, 2000)
    print('weight | solução exata | gradient descent')
    for nome, a, b in zip(['constante'] + NOMES, exato, gd):
        print(f'{nome} | {a:.4f} | {b:.4f}')
    print(f'loss no treino | {perda(exato, Xt, yt):.4f} | {perda(gd, Xt, yt):.4f}')
    for nome, X, y in (('treino', Xt, yt), ('validação', Xv, yv)):
        print(f'MAE, {nome} | {medir(exato, X, y)[0]:.4f} | {medir(gd, X, y)[0]:.4f}')
    print(f'RMSE da solução exata | treino {medir(exato, Xt, yt)[1]:.4f} | validação {medir(exato, Xv, yv)[1]:.4f}')


def potencias(X, grau):
    """Troca cada linha por [z, z**2, ..., z**grau], com z = páginas padronizadas."""
    return [[x[0] ** k for k in range(1, grau + 1)] for x in X]


def grau(Xt, yt, Xv, yv):
    """Polinômios em uma variável, ajustados com as 30 primeiras linhas do treino."""
    print('grau | weights | MAE nas 30 linhas | MAE na validação')
    for g in (1, 2, 3, 5, 8, 12):
        w = ajustar_exato(potencias(Xt[:30], g), yt[:30])
        print(
            f'{g} | {g + 1} | {medir(w, potencias(Xt[:30], g), yt[:30])[0]:.4f} | '
            f'{medir(w, potencias(Xv, g), yv)[0]:.4f}'
        )


def ridge(Xt, yt, Xv, yv):
    print('polinômio de grau 12 nas 30 primeiras linhas do treino')
    print('lambda | maior weight em módulo | MAE nas 30 linhas | MAE na validação')
    P, Pv = potencias(Xt[:30], 12), potencias(Xv, 12)
    for lam in (0, 0.0001, 0.01, 1, 100):
        w = ajustar_exato(P, yt[:30], lam)
        maior = max(abs(p) for p in w[1:])
        print(f'{lam} | {maior:.4f} | {medir(w, P, yt[:30])[0]:.4f} | {medir(w, Pv, yv)[0]:.4f}')
    print('seis entradas e as 355 linhas do treino')
    print('lambda | maior weight em módulo | MAE no treino | MAE na validação')
    for lam in (0, 0.01, 1, 100):
        w = ajustar_exato(Xt, yt, lam)
        maior = max(abs(p) for p in w[1:])
        print(f'{lam} | {maior:.4f} | {medir(w, Xt, yt)[0]:.4f} | {medir(w, Xv, yv)[0]:.4f}')


def ajustar_sgd(X, y, taxa=0.05, epocas=20, lote=32, anotar=None):
    """Descida estocástica: cada passo usa um batch sorteado, e não o treino inteiro."""
    sorteio = random.Random(SEMENTE)
    w = [0.0] * (len(X[0]) + 1)
    ordem = list(range(len(y)))
    for epoca in range(1, epocas + 1):
        sorteio.shuffle(ordem)
        for i in range(0, len(ordem), lote):
            parte = ordem[i:i + lote]
            g = gradiente(w, [X[k] for k in parte], [y[k] for k in parte])
            w = [wj - taxa * gj for wj, gj in zip(w, g)]
        if anotar is not None:
            anotar[epoca] = perda(w, X, y)
    return w


def estocastica(Xt, yt, Xv, yv):
    notas, cheias = {}, dict.fromkeys(range(1, 21))
    w = ajustar_sgd(Xt, yt, anotar=notas)
    ajustar_gd(Xt, yt, 0.05, 20, cheias)
    print('passagens pelo treino | loss, batches de 32 | passos | loss, treino inteiro | passos')
    for e in (1, 2, 5, 10, 20):
        print(f'{e} | {notas[e]:.4f} | {e * 12} | {cheias[e]:.4f} | {e}')
    print(f'loss mínima, pela solução exata | {perda(ajustar_exato(Xt, yt), Xt, yt):.4f}')
    print(f'MAE na validação depois de 20 passagens com batches | {medir(w, Xv, yv)[0]:.4f}')


def com_cruzamento(X):
    """Acrescenta uma sétima entrada: 1 para pedido de balcão com mais de 300 páginas."""
    corte = (300 - 295.0423) / 138.2310  # 300 páginas, na escala padronizada do treino
    return [x + [float(x[2] == 0 and x[0] > corte)] for x in X]


def cruzamento(Xt, yt, Xv, yv):
    print('entradas | MAE no treino | MAE na validação')
    w6 = ajustar_exato(Xt, yt)
    print(f'as seis originais | {medir(w6, Xt, yt)[0]:.4f} | {medir(w6, Xv, yv)[0]:.4f}')
    Ct, Cv = com_cruzamento(Xt), com_cruzamento(Xv)
    w7 = ajustar_exato(Ct, yt)
    print(f'com a entrada balcão e mais de 300 páginas | {medir(w7, Ct, yt)[0]:.4f} | {medir(w7, Cv, yv)[0]:.4f}')
    print(f'weight da entrada nova | {w7[-1]:.4f}')


def ajustar_lasso(X, y, lam, voltas=200):
    """Descida por coordenada: um weight por vez, com um desconto que pode zerá-lo."""
    n, d = len(y), len(X[0])
    w = [sum(y) / n] + [0.0] * d
    quadrados = [sum(x[j] ** 2 for x in X) / n for j in range(d)]
    for _ in range(voltas):
        w[0] += sum(v - prever(w, x) for x, v in zip(X, y)) / n
        for j in range(d):
            # correlação da coluna j com o erro que sobra quando ela sai do modelo
            rho = sum(x[j] * (v - prever(w, x) + w[j + 1] * x[j]) for x, v in zip(X, y)) / n
            w[j + 1] = max(abs(rho) - lam, 0.0) * (1 if rho > 0 else -1) / quadrados[j]
    return w


def lasso(Xt, yt, Xv, yv):
    print('lambda | ' + ' | '.join(NOMES) + ' | weights em zero | MAE na validação')
    for lam in (0, 0.01, 0.05, 0.1, 0.3, 1.0):
        w = ajustar_lasso(Xt, yt, lam)
        zeros = sum(p == 0 for p in w[1:])
        print(f'{lam} | ' + ' | '.join(f'{p:.2f}' for p in w[1:]) + f' | {zeros} | {medir(w, Xv, yv)[0]:.4f}')


def main():
    modos = {
        'sgd': estocastica,
        'interaction': cruzamento,
        'lasso': lasso,
        'one': uma,
        'descent': descida,
        'many': varias,
        'degree': grau,
        'ridge': ridge,
    }
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=modos)
    (Xt, yt), (Xv, yv), _ = carregar()
    modos[cli.parse_args().modo](Xt, yt, Xv, yv)


if __name__ == '__main__':
    main()
