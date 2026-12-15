"""Máquina de vetores de suporte linear: a fronteira com a maior folga.

Execute: python3 svm.py
"""

from base import NOMES, carregar
from logistica import auc, matriz, medidas


def pontuar(w, x):
    return w[0] + sum(p * v for p, v in zip(w[1:], x))


def treinar(X, y, lam=0.01, taxa=0.1, passos=2000):
    """Descida do subgradiente na loss de dobradiça, com custo pelos weights."""
    w = [0.0] * (len(X[0]) + 1)
    sinais = [1 if v == 1 else -1 for v in y]
    for _ in range(passos):
        g = [0.0] + [lam * p for p in w[1:]]
        for x, s in zip(X, sinais):
            if s * pontuar(w, x) < 1:  # dentro da folga ou do lado errado
                g[0] -= s / len(y)
                for j, xj in enumerate(x):
                    g[j + 1] -= s * xj / len(y)
        w = [p - taxa * gj for p, gj in zip(w, g)]
    return w


if __name__ == '__main__':
    (Xt, yt), (Xv, yv), _ = carregar(classe=True)
    w = treinar(Xt, yt)
    print('weight | valor')
    for nome, p in zip(['constante'] + NOMES, w):
        print(f'{nome} | {p:.4f}')
    sinais = [1 if v == 1 else -1 for v in yt]
    margens = [s * pontuar(w, x) for x, s in zip(Xt, sinais)]
    print(
        f'treino | fora da folga {sum(m >= 1 for m in margens)} | '
        f'dentro da folga {sum(0 <= m < 1 for m in margens)} | do lado errado {sum(m < 0 for m in margens)}'
    )
    pontos = [pontuar(w, x) for x in Xv]
    m = matriz(pontos, yv, limiar=0)
    print('validação | VP FP FN VN ' + ' '.join(map(str, m)) + f' | F1 {medidas(*m)[3]:.4f} | AUC {auc(pontos, yv):.4f}')
