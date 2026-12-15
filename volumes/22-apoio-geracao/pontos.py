"""Os dados do volume: pontos em um plano, em três grupos.

Cada ponto faz o papel de uma imagem. Uma imagem de verdade tem milhões de números; aqui são dois,
para que a distribuição inteira caiba em um desenho.
"""

import random

from conta import distancia, normal

CENTROS = [(-2.0, -1.0), (2.0, -1.0), (0.0, 2.0)]
NOMES = ('esquerda', 'direita', 'cima')
ESPALHA = 0.3            # desvio-padrão de cada grupo
RAIO = 0.9               # um ponto é plausível se está a menos de 3 desvios de algum centro


def amostra_real(sorteio):
    """Um ponto dos dados e o número do grupo de onde veio."""
    g = sorteio.randrange(len(CENTROS))
    cx, cy = CENTROS[g]
    return (normal(sorteio, cx, ESPALHA), normal(sorteio, cy, ESPALHA)), g


def grupo_de(p):
    """O grupo mais próximo e a distância até o centro dele."""
    d = [distancia(p, c) for c in CENTROS]
    return d.index(min(d)), min(d)


def medir(pontos):
    """Fração de pontos plausíveis, e que fração deles caiu em cada grupo."""
    conta = [0] * len(CENTROS)
    for p in pontos:
        g, d = grupo_de(p)
        if d < RAIO:
            conta[g] += 1
    return sum(conta) / len(pontos), [c / len(pontos) for c in conta]


def cobertos(fracoes, minimo=0.1):
    """Quantos grupos receberam pelo menos 10% dos pontos."""
    return sum(f >= minimo for f in fracoes)


def resumo(pontos):
    plaus, fr = medir(pontos)
    return (f'plausíveis {plaus:.1%} | ' + ' '.join(f'{n} {f:.0%}' for n, f in zip(NOMES, fr))
            + f' | grupos cobertos {cobertos(fr)} de {len(CENTROS)}')


def desenhar(pontos, largura=49, altura=17, limite=3.5):
    """Um mapa de caracteres do plano. Mais pontos na mesma casa, caractere mais cheio."""
    casas = [[0] * largura for _ in range(altura)]
    for x, y in pontos:
        j = int((x + limite) / (2 * limite) * largura)
        i = int((limite - y) / (2 * limite) * altura)
        if 0 <= i < altura and 0 <= j < largura:
            casas[i][j] += 1
    for linha in casas:
        print(''.join(' ' if n == 0 else '.' if n < 3 else 'o' if n < 8 else '#' for n in linha).rstrip() or '')
