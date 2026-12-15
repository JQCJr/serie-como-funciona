"""O teste CHSH: quatro combinações de medidas, uma soma, e o teto de qualquer tabela pronta.

Uso: python3 chsh.py ideal | measure [--source bell|classica] [--shots 1000] [--seed 7] | limit
"""

import argparse
import itertools
import math
import random

from estados import bell, giro, misturar, porta, probabilidades

ALICE = {'a0': 0, 'a1': 90}       # ângulos, em graus, das duas medidas de Alice
BRUNO = {'b0': 45, 'b1': -45}     # e das duas de Bruno
SINAIS = {('a0', 'b0'): 1, ('a0', 'b1'): 1, ('a1', 'b0'): 1, ('a1', 'b1'): -1}


def pares(estado, a, b):
    """Probabilidades de 00, 01, 10, 11 quando A é medido no ângulo a e B no ângulo b."""
    return probabilidades(porta(porta(estado, giro(-a), 0, 2), giro(-b), 1, 2))


def fonte(nome, a, b):
    if nome == 'bell':
        return pares(bell(), a, b)
    return misturar([(0.5, pares([1, 0, 0, 0], a, b)), (0.5, pares([0, 0, 0, 1], a, b))])


def correlacao(p):
    """+1 quando os dois bits coincidem, −1 quando diferem: a média desse produto."""
    return p[0] + p[3] - p[1] - p[2]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('ideal', 'measure', 'limit'))
    cli.add_argument('--source', dest='fonte', choices=('bell', 'classica'), default='bell')
    cli.add_argument('--shots', type=int, default=1000)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    if opt.modo == 'ideal':
        print('medidas | E, par de Bell | E, mistura de 00 e 11')
        somas = {'bell': 0.0, 'classica': 0.0}
        for (a, b), sinal in SINAIS.items():
            linha = []
            for nome in ('bell', 'classica'):
                e = correlacao(fonte(nome, ALICE[a], BRUNO[b]))
                somas[nome] += sinal * e
                linha.append(f'{e:+.4f}')
            print(f'{a}, {b} | ' + ' | '.join(linha))
        print(f"S = E(a0,b0) + E(a0,b1) + E(a1,b0) − E(a1,b1) | {somas['bell']:.4f} | "
              f"{somas['classica']:.4f}")
        print(f'teto de qualquer tabela pronta | 2 | 2√2 = {2 * math.sqrt(2):.4f}')
    elif opt.modo == 'measure':
        sorteio = random.Random(opt.semente)
        s = 0.0
        print(f'fonte | {opt.fonte} | {opt.shots} shots por combinação')
        for (a, b), sinal in SINAIS.items():
            p = fonte(opt.fonte, ALICE[a], BRUNO[b])
            iguais = sum(sorteio.random() < p[0] + p[3] for _ in range(opt.shots))
            e = (2 * iguais - opt.shots) / opt.shots
            s += sinal * e
            print(f'{a}, {b} | coincidem {iguais} de {opt.shots} | E estimada {e:+.3f}')
        print(f'S estimado | {s:.3f}')
    else:
        # Toda tabela pronta: uma resposta fixa, +1 ou −1, para cada uma das quatro medidas.
        valores = []
        for a0, a1, b0, b1 in itertools.product((1, -1), repeat=4):
            valores.append(a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1)
        print(f'tabelas prontas possíveis | {len(valores)}')
        print(f'valores de S que aparecem | {sorted(set(valores))}')
        print(f'maior S de uma tabela pronta | {max(valores)}')
        print('uma mistura de tabelas faz a média desses valores, e não passa de 2')


if __name__ == '__main__':
    main()
