"""Componentes principais: as direções em que as encomendas mais variam.

Execute: python3 componentes.py
"""

from statistics import mean, pstdev
from base import NOMES, bruto, ler


def padronizar_tudo(X):
    colunas = list(zip(*X))
    medias, desvios = [mean(c) for c in colunas], [pstdev(c) for c in colunas]
    return [[(v - m) / d for v, m, d in zip(x, medias, desvios)] for x in X]


def covariancia(Z):
    n, d = len(Z), len(Z[0])
    return [[sum(z[i] * z[j] for z in Z) / n for j in range(d)] for i in range(d)]


def direcao_principal(C, voltas=500):
    """Iteração de potência: multiplicar um vetor por C muitas vezes o alinha à maior direção."""
    v = [1.0] * len(C)
    for _ in range(voltas):
        w = [sum(c * x for c, x in zip(linha, v)) for linha in C]
        norma = sum(x * x for x in w) ** 0.5
        v = [x / norma for x in w]
    valor = sum(v[i] * sum(C[i][j] * v[j] for j in range(len(v))) for i in range(len(v)))
    return valor, v


def componentes(C, quantos):
    """Acha uma direção, retira da matriz o que ela explica e repete."""
    C = [linha[:] for linha in C]
    achados = []
    for _ in range(quantos):
        valor, v = direcao_principal(C)
        achados.append((valor, v))
        C = [[C[i][j] - valor * v[i] * v[j] for j in range(len(v))] for i in range(len(v))]
    return achados


if __name__ == '__main__':
    Z = padronizar_tudo([bruto(r) for r in ler()])
    C = covariancia(Z)
    total = sum(C[i][i] for i in range(len(C)))
    print('componente | variância | parcela do total | ' + ' | '.join(NOMES))
    acumulado = 0.0
    for k, (valor, v) in enumerate(componentes(C, 6), 1):
        if v[0] < 0:
            v = [-x for x in v]
        acumulado += valor
        print(f'{k} | {valor:.4f} | {100 * valor / total:.1f}% | ' + ' | '.join(f'{x:+.2f}' for x in v))
    print(f'soma das seis variâncias | {acumulado:.4f} | número de colunas | {total:.4f}')
