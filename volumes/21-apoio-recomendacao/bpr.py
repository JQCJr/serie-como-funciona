"""Aprender com compras, sem notas: fatoração treinada com pares comprado e não
comprado (BPR).

Uso: python3 bpr.py train | neighbors T064
"""

import math
import random
import sys

from comum import dividir, linha, medir, titulos, vistos

SEMENTE = 5


def treinar(treino, validacao, k=16, epocas=30, taxa=0.05, reg=0.01, mostrar=True):
    """Para cada compra (cliente u, título i), sorteia um título j que u não comprou
    e ajusta os vetores para que a nota de i passe a de j: a ordem importa, não o
    valor."""
    sorteio = random.Random(SEMENTE)
    tits = sorted(titulos())
    ja = vistos(treino)
    p = {u: [sorteio.gauss(0, 0.1) for _ in range(k)] for u in sorted(ja)}
    q = {t: [sorteio.gauss(0, 0.1) for _ in range(k)] for t in tits}
    pares = sorted({(c['cliente'], c['titulo']) for c in treino})

    def recomendar(u, comprados, n):
        if u not in p:
            return []
        nota = {
            t: sum(a * b for a, b in zip(p[u], q[t]))
            for t in tits
            if t not in comprados
        }
        return sorted(nota, key=lambda t: (-nota[t], t))[:n]

    if mostrar:
        print('época | recall@10 na validação | NDCG@10 na validação')
    for e in range(1, epocas + 1):
        sorteio.shuffle(pares)
        for u, i in pares:
            j = sorteio.choice(tits)
            while j in ja[u]:
                j = sorteio.choice(tits)
            pu, qi, qj = p[u], q[i], q[j]
            x = sum(a * (b - c) for a, b, c in zip(pu, qi, qj))
            g = 1 / (1 + math.exp(min(x, 30)))  # quanto falta para i passar j
            for f in range(k):
                puf, qif, qjf = pu[f], qi[f], qj[f]
                pu[f] += taxa * (g * (qif - qjf) - reg * puf)
                qi[f] += taxa * (g * puf - reg * qif)
                qj[f] += taxa * (-g * puf - reg * qjf)
        if mostrar and e in (1, 5, 10, 20, 30):
            r, n, _ = medir(recomendar, validacao, treino)
            print(f'{e} | {r:.3f} | {n:.3f}')
    return recomendar, q


def cosseno(a, b):
    return sum(x * y for x, y in zip(a, b)) / math.sqrt(
        sum(x * x for x in a) * sum(y * y for y in b)
    )


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'train'
    treino, validacao, teste = dividir()
    tits = titulos()
    if modo == 'train':
        recomendar, _ = treinar(treino, validacao)
        print('modelo | recall@10 | NDCG@10 | cobertura do catálogo')
        linha('BPR, teste', medir(recomendar, teste, treino), len(tits))
    elif modo == 'neighbors':
        _, q = treinar(treino, validacao, mostrar=False)
        t = sys.argv[2]
        print(f'{t} | {tits[t]["nome"]} | {tits[t]["genero"]}')
        perto = sorted(
            (b for b in q if b != t), key=lambda b: -cosseno(q[t], q[b])
        )[:5]
        for b in perto:
            print(
                f'  {cosseno(q[t], q[b]):.3f} | {b} | {tits[b]["nome"]} | '
                f'{tits[b]["genero"]}'
            )
    else:
        sys.exit('Uso: python3 bpr.py train | neighbors T064')


if __name__ == '__main__':
    main()
