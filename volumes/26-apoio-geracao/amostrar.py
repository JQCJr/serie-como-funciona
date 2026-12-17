"""Gerar é sortear de uma distribuição aprendida. O modelo mais simples: uma gaussiana.

Uso: python3 amostrar.py data | gaussian  [--seed 7]
"""

import argparse
import math
import random

from conta import normal, soma
from pontos import amostra_real, desenhar, resumo


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('data', 'gaussian'))
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    sorteio = random.Random(opt.semente)
    dados = [amostra_real(sorteio)[0] for _ in range(600)]
    if opt.modo == 'data':
        print('600 pontos dos dados')
        desenhar(dados)
        print(resumo(dados))
        return
    # "Treino": medir a média e o desvio-padrão de cada coordenada. São 4 números.
    mx, my = soma(p[0] for p in dados) / 600, soma(p[1] for p in dados) / 600
    sx = math.sqrt(soma((p[0] - mx) * (p[0] - mx) for p in dados) / 600)
    sy = math.sqrt(soma((p[1] - my) * (p[1] - my) for p in dados) / 600)
    print(f'modelo: média ({mx:+.2f}, {my:+.2f}) | desvio-padrão ({sx:.2f}, {sy:.2f})')
    gerados = [(normal(sorteio, mx, sx), normal(sorteio, my, sy)) for _ in range(600)]
    print('600 pontos gerados pelo modelo')
    desenhar(gerados)
    print(resumo(gerados))


if __name__ == '__main__':
    main()
