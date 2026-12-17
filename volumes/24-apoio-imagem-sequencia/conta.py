"""Contas que dão o mesmo resultado em qualquer computador.

As funções exp e log do módulo math vêm da biblioteca do sistema, e duas bibliotecas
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


def sigmoide(z):
    return 1.0 / (1.0 + exp(-z)) if z >= 0 else 1.0 - 1.0 / (1.0 + exp(z))
