"""Roda um experimento: calcula a distribuição ideal, sorteia as leituras e imprime a tabela.

Uso: python3 experimentar.py CASO [--base Z|X] [--shots 64] [--seed 7] [--error 0]
                                  [--degrees 60] [--target 10]
Casos: h, hh, hzh, h-measure-h, phase, mixture, bell, classical-pair, grover, secret.
"""

import argparse
import random

from estados import CASOS, com_erro, distribuicao


def sortear(p, shots, semente):
    """Sorteia shots leituras da distribuição p. A mesma semente repete a amostra."""
    sorteio = random.Random(semente)
    contagem = [0] * len(p)
    for _ in range(shots):
        r, acumulado = sorteio.random(), 0.0
        for i, pi in enumerate(p):
            acumulado += pi
            if r < acumulado:
                break
        contagem[i] += 1
    return contagem


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('caso', choices=CASOS)
    cli.add_argument('--base', choices=('Z', 'X'), default='Z')
    cli.add_argument('--shots', type=int, default=64)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    cli.add_argument('--error', dest='erro', type=float, default=0.0)
    cli.add_argument('--degrees', dest='graus', type=float, default=60.0)
    cli.add_argument('--target', dest='alvo', choices=('00', '01', '10', '11'), default='10')
    opt = cli.parse_args()
    nomes, ideal = distribuicao(opt.caso, opt.base, opt.graus, opt.alvo)
    if opt.erro:
        registrada = com_erro(ideal, opt.erro)
        contagem = sortear(registrada, opt.shots, opt.semente)
        print('saída | P ideal | P após erro | frequência | contagem')
        for nome, a, b, c in zip(nomes, ideal, registrada, contagem):
            print(f'{nome} | {a:.1%} | {b:.1%} | {c / opt.shots:.1%} | {c}')
    else:
        contagem = sortear(ideal, opt.shots, opt.semente)
        print('saída | P ideal | contagem')
        for nome, a, c in zip(nomes, ideal, contagem):
            print(f'{nome} | {a:.4f} | {c}')


if __name__ == '__main__':
    main()
