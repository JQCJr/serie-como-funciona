"""Contas que dão o mesmo resultado em qualquer computador.

As funções exp, log e tanh do módulo math vêm da biblioteca do sistema, e duas bibliotecas
podem discordar no último algarismo. Em um treino longo, essa diferença cresce e muda o
resultado. As funções abaixo usam só soma, subtração, multiplicação, divisão e raiz quadrada,
que o padrão dos números de ponto flutuante define até o último algarismo.
"""

import math

LN2 = 0.6931471805599453


def soma(itens):
    """Soma da esquerda para a direita. A função sum do Python mudou de método na versão 3.12."""
    total = 0.0
    for v in itens:
        total += v
    return total


def exp(x):
    """e elevado a x. Reduz x a um resto pequeno e soma uma série de 13 termos."""
    if x > 700.0:
        x = 700.0
    elif x < -700.0:
        return 0.0
    k = int(x / LN2 + (0.5 if x >= 0 else -0.5))        # x = k × ln 2 + r, com r pequeno
    r = x - k * LN2
    s = 1.0
    for n in (13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1):
        s = 1.0 + s * r / n
    return math.ldexp(s, k)                             # multiplicar por 2 elevado a k é exato


def log(x):
    """Logaritmo natural, para x positivo."""
    m, k = math.frexp(x)                                # x = m × 2 elevado a k, com m entre 0,5 e 1
    if m < 0.7071067811865476:
        m, k = 2.0 * m, k - 1
    z = (m - 1.0) / (m + 1.0)
    z2, s = z * z, 0.0
    for n in (27, 25, 23, 21, 19, 17, 15, 13, 11, 9, 7, 5, 3, 1):
        s = s * z2 + 1.0 / n
    return 2.0 * z * s + k * LN2


def sigmoide(z):
    return 1.0 / (1.0 + exp(-z)) if z >= 0 else 1.0 - 1.0 / (1.0 + exp(z))


def suave(z):
    """Ativação entre −1 e 1, com a forma da tanh e sem exponencial: z / (1 + |z|)."""
    return z / (1.0 + (z if z >= 0 else -z))


def suave_derivada(a):
    """A derivada, escrita a partir do valor a que a ativação devolveu: (1 − |a|) ao quadrado."""
    d = 1.0 - (a if a >= 0 else -a)
    return d * d


def normal(sorteio, media=0.0, desvio=1.0):
    """Um sorteio da distribuição normal, pelo método polar."""
    while True:
        u, v = 2.0 * sorteio.random() - 1.0, 2.0 * sorteio.random() - 1.0
        s = u * u + v * v
        if 0.0 < s < 1.0:
            return media + desvio * u * math.sqrt(-2.0 * log(s) / s)


def distancia(p, q):
    return math.sqrt((p[0] - q[0]) * (p[0] - q[0]) + (p[1] - q[1]) * (p[1] - q[1]))
