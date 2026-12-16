"""O corredor de três casas: como a recompensa do fim chega ao começo.

Uso: python3 corredor.py [--gamma 0.9] [--cells 3]
"""

import argparse


def valores(casas, gama):
    """Do fim para o começo: valor = recompensa imediata + gama × valor da casa seguinte."""
    v = [0.0] * casas
    v[-1] = 1.0                      # chegar à última casa vale 1
    for i in range(casas - 2, -1, -1):
        v[i] = 0.0 + gama * v[i + 1]
    return v


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--gamma', dest='gama', type=float, default=0.9)
    cli.add_argument('--cells', dest='casas', type=int, default=3)
    opt = cli.parse_args()
    nomes = [chr(ord('A') + i) for i in range(opt.casas)]
    print(f'corredor | {" → ".join(nomes)} | gama {opt.gama:g}')
    for nome, v in zip(nomes, valores(opt.casas, opt.gama)):
        print(f'valor de {nome} | {v:.4f}')


if __name__ == '__main__':
    main()
