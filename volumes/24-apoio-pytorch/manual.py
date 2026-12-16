"""A rede do volume 20, em Python puro: as funções foram copiadas do laboratório daquele volume.

Serve de régua: o PyTorch tem de dar os mesmos números que estas contas.
Uma rede é guardada como (unidades, saida, vies):
    unidades = lista de [weight de A, weight de B, bias], uma por unidade oculta
    saida    = lista com um weight por unidade oculta
    vies     = bias da saída
"""
import math
import random

# Rede 2–2–1 com os weights iniciais escolhidos à mão, como no volume 20.
PARTIDA_A_MAO = ([[0.6, -0.4, 0.0], [-0.4, 0.6, 0.0]], [0.3, 0.3], 0.0)


def cantos(por_quadrante, semente, centro=1.0, ruido=0.24):
    """Leituras em torno dos quatro cantos (±centro, ±centro)."""
    rng = random.Random(semente)
    dados = []
    for sinal_a in (-1, 1):
        for sinal_b in (-1, 1):
            for _ in range(por_quadrante):
                a = sinal_a * centro + rng.uniform(-ruido, ruido)
                b = sinal_b * centro + rng.uniform(-ruido, ruido)
                dados.append((a, b, int(a * b < 0)))
    return dados


def plano(quantos, semente, limite=1.2, margem=0.03):
    """Leituras espalhadas pelo plano inteiro, fora de uma faixa fina em torno dos eixos."""
    rng = random.Random(semente)
    dados = []
    while len(dados) < quantos:
        a, b = rng.uniform(-limite, limite), rng.uniform(-limite, limite)
        if abs(a) > margem and abs(b) > margem:
            dados.append((a, b, int(a * b < 0)))
    return dados


def sigmoide(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    t = math.exp(z)
    return t / (1 + t)


def passagem(rede, a, b):
    unidades, saida, vies = rede
    h = [max(0.0, u[0] * a + u[1] * b + u[2]) for u in unidades]
    return h, sum(v * x for v, x in zip(saida, h)) + vies


def logit(rede, a, b):
    return passagem(rede, a, b)[1]


def perda(z, alvo):
    """Entropia cruzada calculada a partir do logit, de forma estável."""
    return max(z, 0) - alvo * z + math.log1p(math.exp(-abs(z)))


def copiar(rede):
    return ([list(u) for u in rede[0]], list(rede[1]), rede[2])


def passo(rede, treino, taxa):
    """Uma atualização com o batch completo. Todas as derivadas usam os weights antigos."""
    unidades, saida, vies = rede
    largura = len(unidades)
    g_u = [[0.0, 0.0, 0.0] for _ in range(largura)]
    g_s = [0.0] * largura
    g_v = 0.0
    for a, b, alvo in treino:
        h, z = passagem(rede, a, b)
        d = sigmoide(z) - alvo
        g_v += d
        for j in range(largura):
            g_s[j] += d * h[j]
            if h[j] > 0:                      # derivada da ReLU: 1 no ramo positivo, 0 no outro
                dj = d * saida[j]
                g_u[j][0] += dj * a
                g_u[j][1] += dj * b
                g_u[j][2] += dj
    n = len(treino)
    novas = [[u[k] - taxa * g_u[j][k] / n for k in range(3)] for j, u in enumerate(unidades)]
    return (novas, [v - taxa * g / n for v, g in zip(saida, g_s)], vies - taxa * g_v / n)


def medir(rede, dados, limiar=0.5):
    soma, acertos, matriz = 0.0, 0, [[0, 0], [0, 0]]
    for a, b, alvo in dados:
        z = logit(rede, a, b)
        previsto = int(z >= 0) if limiar == 0.5 else int(sigmoide(z) >= limiar)
        matriz[alvo][previsto] += 1
        acertos += previsto == alvo
        soma += perda(z, alvo)
    return {"perda": soma / len(dados), "acertos": acertos, "total": len(dados), "matriz": matriz}
