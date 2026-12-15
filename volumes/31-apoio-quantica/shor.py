"""A parte quântica do algoritmo de Shor para N = 15: achar o período de uma base.

Uso: python3 shor.py [--base 2] [--shots 16] [--seed 7]
São 8 qubits: 4 de contagem e 4 de trabalho, ou 256 amplitudes. A exponenciação modular é
aplicada como uma troca de rótulos, que é o que ela faz. A transformada é calculada inteira.
"""

import argparse
import cmath
import math
import random
from fractions import Fraction

N = 15
T = 4                 # qubits de contagem
Q = 2 ** T            # 16 valores de contagem


def preparar(base):
    """Soma uniforme sobre x, com o registrador de trabalho em base**x mod N."""
    estado = {}
    for x in range(Q):
        estado[(x, pow(base, x, N))] = 1 / math.sqrt(Q)
    return estado


def transformar(estado):
    """Transformada de Fourier inversa no registrador de contagem, para cada valor de trabalho."""
    saida = {}
    for (x, w), a in estado.items():
        for y in range(Q):
            fator = cmath.exp(-2j * math.pi * x * y / Q) / math.sqrt(Q)
            saida[(y, w)] = saida.get((y, w), 0) + a * fator
    return saida


def leituras(estado):
    """Probabilidade de cada valor do registrador de contagem."""
    p = [0.0] * Q
    for (y, _), a in estado.items():
        p[y] += abs(a) ** 2
    return p


def interpretar(y, base):
    """Da leitura y ao período candidato, por fração de denominador pequeno, e aos fatores."""
    r = Fraction(y, Q).limit_denominator(N).denominator
    if pow(base, r, N) != 1:
        return r, 'não é o período'
    if r % 2:
        return r, 'período ímpar: trocar de base'
    meio = pow(base, r // 2, N)
    fatores = sorted({math.gcd(meio - 1, N), math.gcd(meio + 1, N)})
    if fatores in ([1, N], [N]):
        return r, 'par trivial: trocar de base'
    return r, f'fatores {fatores[0]} e {fatores[1]}'


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--base', type=int, default=2)
    cli.add_argument('--shots', type=int, default=16)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    if math.gcd(opt.base, N) != 1 or not 1 < opt.base < N:
        raise SystemExit(f'a base precisa ficar entre 2 e 14 e não ter fator comum com {N}')
    print(f'N = {N} | base {opt.base} | restos | ' +
          ' '.join(str(pow(opt.base, k, N)) for k in range(8)))
    p = leituras(transformar(preparar(opt.base)))
    sorteio = random.Random(opt.semente)
    contagem = [0] * Q
    for _ in range(opt.shots):
        r, acumulado = sorteio.random(), 0.0
        for y, py in enumerate(p):
            acumulado += py
            if r < acumulado:
                break
        contagem[y] += 1
    print('leitura | P ideal | contagem | fração | período candidato | resultado')
    for y in range(Q):
        if p[y] > 1e-9:
            r, nota = interpretar(y, opt.base)
            print(f'{y} | {p[y]:.4f} | {contagem[y]} | {Fraction(y, Q)} | {r} | {nota}')


if __name__ == '__main__':
    main()
