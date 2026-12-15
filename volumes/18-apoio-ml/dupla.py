"""Dupla descida: o erro no teste sobe até o modelo decorar o treino, e depois volta a cair.

Uso: python3 dupla.py [--examples 30] [--repeats 21]
Os dados são fabricados aqui: 4 entradas, uma regra fixa e ruído. O modelo soma unidades
sorteadas do tipo max(0, pesos · x + viés) e só ajusta o peso de saída de cada uma.
Com menos unidades que exemplos, o ajuste é o de mínimos quadrados. Com mais, há muitas
soluções que acertam todo o treino, e o programa fica com a de pesos menores.
"""

import argparse
import random

ENTRADAS = 4


def soma(itens):
    total = 0.0
    for v in itens:
        total += v
    return total


def regra(x):
    return x[0] - 0.5 * x[1] + 0.8 * x[2] * x[3]


def resolver(a, b):
    """Sistema linear por eliminação, com troca de linhas."""
    n = len(a)
    m = [a[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        maior = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[maior] = m[maior], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (m[i][n] - soma(m[i][k] * x[k] for k in range(i + 1, n))) / m[i][i]
    return x


def unidades(x, sorteadas):
    return [max(0.0, soma(p * v for p, v in zip(u[:-1], x)) + u[-1]) for u in sorteadas]


def ajustar(f, ys, minimo=1e-8):
    n, p = len(f), len(f[0])
    if p <= n:      # menos unidades que exemplos: mínimos quadrados
        a = [[soma(f[i][u] * f[i][v] for i in range(n)) + (minimo if u == v else 0.0) for v in range(p)] for u in range(p)]
        return resolver(a, [soma(f[i][u] * ys[i] for i in range(n)) for u in range(p)])
    k = [[soma(f[i][u] * f[j][u] for u in range(p)) + (minimo if i == j else 0.0) for j in range(n)] for i in range(n)]
    alfa = resolver(k, ys)      # mais unidades que exemplos: a solução de pesos menores
    return [soma(alfa[i] * f[i][u] for i in range(n)) for u in range(p)]


def rodada(p, semente, n):
    s = random.Random(semente)
    ponto = lambda: [s.uniform(-1, 1) for _ in range(ENTRADAS)]
    xs = [ponto() for _ in range(n)]
    ys = [regra(x) + s.uniform(-0.3, 0.3) for x in xs]
    teste = [ponto() for _ in range(200)]
    sorteadas = [[s.uniform(-1, 1) for _ in range(ENTRADAS + 1)] for _ in range(p)]
    pesos = ajustar([unidades(x, sorteadas) for x in xs], ys)
    prever = lambda x: soma(w * u for w, u in zip(pesos, unidades(x, sorteadas)))
    treino = soma((prever(x) - y) ** 2 for x, y in zip(xs, ys)) / n
    return treino, soma((prever(x) - regra(x)) ** 2 for x in teste) / len(teste)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--examples', dest='exemplos', type=int, default=30)
    p.add_argument('--repeats', dest='repeticoes', type=int, default=21)
    opt = p.parse_args()
    print(f'{opt.exemplos} exemplos de treino | mediana de {opt.repeticoes} sorteios | erro quadrático médio')
    print('unidades | erro no treino | erro no teste')
    for unid in (5, 10, 20, 25, 28, 30, 32, 35, 40, 60, 120, 300):
        r = [rodada(unid, 100 + k, opt.exemplos) for k in range(opt.repeticoes)]
        meio = opt.repeticoes // 2
        print(f'{unid} | {sorted(t for t, _ in r)[meio]:.3f} | {sorted(t for _, t in r)[meio]:.3f}')
