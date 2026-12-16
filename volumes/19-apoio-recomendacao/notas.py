"""Prever a nota: média, vieses e fatoração de matrizes, por descida de gradiente.

Uso: python3 notas.py baseline | factor [--k 8]
"""

import argparse
import math
import random

from comum import ler

SEMENTE = 3


def separar():
    """As compras com nota, sorteadas: 80% treino, 10% validação, 10% teste."""
    notas = [
        (c['cliente'], c['titulo'], int(c['nota']))
        for c in ler('compras.csv')
        if c['nota']
    ]
    random.Random(SEMENTE).shuffle(notas)
    a, b = len(notas) * 8 // 10, len(notas) * 9 // 10
    return notas[:a], notas[a:b], notas[b:]


def rmse(prever, lista):
    return math.sqrt(sum((prever(u, i) - r) ** 2 for u, i, r in lista) / len(lista))


def vieses(treino, reg=5.0):
    """Nota = média + viés do cliente + viés do título. O reg puxa para zero os
    vieses de quem tem poucas notas: dez notas altas dizem mais que uma."""
    mu = sum(r for _, _, r in treino) / len(treino)
    bi, bu = {}, {}
    por_titulo, por_cliente = {}, {}
    for u, i, r in treino:
        por_titulo.setdefault(i, []).append(r - mu)
    for i, d in por_titulo.items():
        bi[i] = sum(d) / (len(d) + reg)
    for u, i, r in treino:
        por_cliente.setdefault(u, []).append(r - mu - bi.get(i, 0))
    for u, d in por_cliente.items():
        bu[u] = sum(d) / (len(d) + reg)
    return mu, bu, bi


def fatorar(treino, validacao, k=8, epocas=80, taxa=0.02, reg=0.2):
    """Cada cliente e cada título ganham um vetor de k números. A nota prevista é a
    dos vieses mais o produto escalar dos dois vetores."""
    sorteio = random.Random(SEMENTE)
    mu, bu, bi = vieses(treino)
    p, q = {}, {}

    def vetor():
        return [sorteio.gauss(0, 0.1) for _ in range(k)]

    def prever(u, i):
        pu, qi = p.get(u), q.get(i)
        dot = sum(a * b for a, b in zip(pu, qi)) if pu and qi else 0.0
        return min(5.0, max(1.0, mu + bu.get(u, 0) + bi.get(i, 0) + dot))

    for u, i, _ in treino:
        p.setdefault(u, vetor())
        q.setdefault(i, vetor())
    ordem = list(treino)
    historico = []
    for e in range(1, epocas + 1):
        sorteio.shuffle(ordem)
        for u, i, r in ordem:
            erro = r - (mu + bu[u] + bi[i] + sum(a * b for a, b in zip(p[u], q[i])))
            bu[u] += taxa * (erro - reg * bu[u])
            bi[i] += taxa * (erro - reg * bi[i])
            for f in range(k):
                pf, qf = p[u][f], q[i][f]
                p[u][f] += taxa * (erro * qf - reg * pf)
                q[i][f] += taxa * (erro * pf - reg * qf)
        historico.append((e, rmse(prever, treino), rmse(prever, validacao)))
    return prever, historico


def main():
    ap = argparse.ArgumentParser(description='Prever a nota')
    ap.add_argument('mode', choices=['baseline', 'factor'])
    ap.add_argument('--k', type=int, default=8)
    a = ap.parse_args()
    treino, validacao, teste = separar()
    if a.mode == 'baseline':
        print(
            f'notas | treino {len(treino)} | validação {len(validacao)} | teste '
            f'{len(teste)}'
        )
        mu, bu, bi = vieses(treino)
        print('modelo | RMSE no treino | na validação | no teste')

        def media(u, i):
            return mu

        print(
            f'média de todas, {mu:.2f} | {rmse(media, treino):.3f} | '
            f'{rmse(media, validacao):.3f} | {rmse(media, teste):.3f}'
        )

        def com_vieses(u, i):
            return min(5.0, max(1.0, mu + bu.get(u, 0) + bi.get(i, 0)))

        print(
            f'média e vieses | {rmse(com_vieses, treino):.3f} | '
            f'{rmse(com_vieses, validacao):.3f} | {rmse(com_vieses, teste):.3f}'
        )
    else:
        prever, historico = fatorar(treino, validacao, k=a.k)
        print(f'fatoração, k = {a.k}')
        print('época | RMSE no treino | RMSE na validação')
        for e, t, v in historico:
            if e in (1, 10, 20, 40, 60, 80):
                print(f'{e} | {t:.3f} | {v:.3f}')
        print(f'RMSE no teste | {rmse(prever, teste):.3f}')


if __name__ == '__main__':
    main()
