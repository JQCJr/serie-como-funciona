"""Solução do problema aberto do bloco D: a mesma reta por três caminhos.
Só a biblioteca padrão. Uso: python3 reta.py"""
import random

# Os doze pontos do enunciado: páginas (em centenas) e dias até a entrega.
X = [1.2, 1.8, 2.0, 2.5, 2.9, 3.1, 3.6, 4.0, 4.4, 5.0, 5.3, 6.1]
Y = [2.1, 2.6, 2.4, 3.0, 3.5, 3.2, 3.9, 4.4, 4.2, 5.1, 5.0, 5.9]
n = len(X)


def caminho_1_matrizes(xs, ys):
    """Equações normais: (XᵀX) w = Xᵀy, com X = [1 x]. Um sistema 2 × 2."""
    m = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    det = m * sxx - sx * sx
    w0 = (sxx * sy - sx * sxy) / det
    w1 = (m * sxy - sx * sy) / det
    return w0, w1, [[m, sx], [sx, sxx]]


def autovalores_2x2(a):
    (p, q), (r, s) = a
    tr, det = p + s, p * s - q * r
    disc = (tr * tr / 4 - det) ** 0.5
    return tr / 2 + disc, tr / 2 - disc


def caminho_2_gradiente(taxa, passos_max=200000, xs=None):
    """Descida de gradiente na loss L = (1/2n) Σ (w0 + w1 x − y)², a partir de zero."""
    xs = xs or X
    w0 = w1 = 0.0
    for passo in range(1, passos_max + 1):
        e = [w0 + w1 * x - y for x, y in zip(xs, Y)]
        g0 = sum(e) / n
        g1 = sum(ei * x for ei, x in zip(e, xs)) / n
        n0, n1 = w0 - taxa * g0, w1 - taxa * g1
        if abs(n0) > 1e9 or abs(n1) > 1e9:
            return None, passo
        if abs(n0 - w0) < 1e-9 and abs(n1 - w1) < 1e-9:
            return (n0, n1), passo
        w0, w1 = n0, n1
    return (w0, w1), passos_max


def caminho_3_bootstrap(repeticoes=2000, semente=7):
    """Sorteia doze pontos com reposição, refaz a reta e guarda a inclinação."""
    rnd = random.Random(semente)
    inclinacoes = []
    for _ in range(repeticoes):
        idx = [rnd.randrange(n) for _ in range(n)]
        xs, ys = [X[i] for i in idx], [Y[i] for i in idx]
        if len(set(xs)) < 2:
            continue
        inclinacoes.append(caminho_1_matrizes(xs, ys)[1])
    inclinacoes.sort()
    k = len(inclinacoes)
    return inclinacoes[int(0.025 * k)], inclinacoes[int(0.975 * k) - 1], k


w0, w1, xtx = caminho_1_matrizes(X, Y)
print(f"1 · equações normais: w0 = {w0:.4f}, w1 = {w1:.4f}")
lmax, lmin = autovalores_2x2([[v / n for v in linha] for linha in xtx])
print(f"   autovalores de XᵀX/n: {lmax:.4f} e {lmin:.4f} | taxa máxima estável 2/λmax = {2 / lmax:.4f}")
for taxa in (0.05, 0.13, 0.14):
    w, passos = caminho_2_gradiente(taxa)
    if w is None:
        print(f"2 · descida com taxa {taxa:.2f}: diverge (passo {passos})")
    else:
        print(f"2 · descida com taxa {taxa:.2f}: w0 = {w[0]:.4f}, w1 = {w[1]:.4f} em {passos} passos")
a, b, k = caminho_3_bootstrap()
print(f"3 · bootstrap, {k} repetições, semente 7: inclinação entre {a:.4f} e {b:.4f} (95%)")
media = sum(X) / n
centrado = [x - media for x in X]
w, passos = caminho_2_gradiente(0.5, xs=centrado)
print(f"   com x centrado na média ({media:.4f}) e taxa 0.50: inclinação {w[1]:.4f} em {passos} passos;"
      f" o intercepto volta a ser {w[0] - w[1] * media:.4f}")
