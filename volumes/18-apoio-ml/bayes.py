"""Naive Bayes: cada entrada vota em separado, como se não dependesse das outras.

Execute: python3 bayes.py
"""

from math import exp, log, pi
from statistics import mean, pstdev
from base import NOMES, carregar
from logistica import auc, matriz, medidas, perda_de


def treinar(X, y):
    """Para cada classe: sua frequência e, por coluna, o que basta para a verossimilhança."""
    modelo = {}
    for classe in (0, 1):
        linhas = [x for x, v in zip(X, y) if v == classe]
        colunas = []
        for j in range(len(X[0])):
            valores = [x[j] for x in linhas]
            if j < 2:  # páginas e preço: uma curva normal por classe
                colunas.append(('normal', mean(valores), pstdev(valores)))
            else:  # colunas de 0 e 1: a proporção de uns, com um caso imaginário de cada
                colunas.append(('proporcao', (sum(valores) + 1) / (len(valores) + 2)))
        modelo[classe] = (len(linhas) / len(y), colunas)
    return modelo


def log_verossimilhanca(coluna, valor):
    if coluna[0] == 'normal':
        _, m, d = coluna
        return -log(d * (2 * pi) ** 0.5) - (valor - m) ** 2 / (2 * d * d)
    p = coluna[1]
    return log(p if valor == 1 else 1 - p)


def probabilidade(modelo, x):
    """Regra de Bayes, com a soma dos logaritmos no lugar do produto."""
    nota = {}
    for classe, (frequencia, colunas) in modelo.items():
        nota[classe] = log(frequencia) + sum(log_verossimilhanca(c, v) for c, v in zip(colunas, x))
    return 1 / (1 + exp(nota[0] - nota[1]))


if __name__ == '__main__':
    (Xt, yt), (Xv, yv), _ = carregar(classe=True)
    modelo = treinar(Xt, yt)
    print('coluna | sem atraso | com atraso')
    for j, nome in enumerate(NOMES):
        a, b = modelo[0][1][j], modelo[1][1][j]
        if a[0] == 'normal':
            print(f'{nome} | média {a[1]:.4f}, desvio {a[2]:.4f} | média {b[1]:.4f}, desvio {b[2]:.4f}')
        else:
            print(f'{nome} | proporção {a[1]:.4f} | proporção {b[1]:.4f}')
    p = [probabilidade(modelo, x) for x in Xv]
    print(f'validação | loss {perda_de(p, yv):.4f} | AUC {auc(p, yv):.4f} | F1 {medidas(*matriz(p, yv))[3]:.4f}')
