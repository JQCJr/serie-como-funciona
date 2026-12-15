"""Teletransporte: o estado de um qubit passa de Alice a Bruno com um par de Bell e dois bits.

Uso: python3 teleporte.py [--degrees 60]
O qubit Q começa em cos(θ/2)|0⟩ + sen(θ/2)|1⟩. A ordem dos qubits no rótulo é Q, A, B.
"""

import argparse
import math

from estados import H, X, Z, cnot, giro, medir, porta, probabilidades, zero


def preparar(graus):
    estado = porta(zero(3), giro(graus), 0, 3)      # o estado a enviar, no qubit Q
    estado = porta(estado, H, 1, 3)                 # par de Bell entre A e B
    estado = cnot(estado, 1, 2, 3)
    estado = cnot(estado, 0, 1, 3)                  # Alice junta Q e A
    return porta(estado, H, 0, 3)


def chance_de_um(estado):
    """Chance de ler 1 no qubit B, o último."""
    return sum(p for i, p in enumerate(probabilidades(estado)) if i & 1)


def fidelidade(estado, q, a, graus):
    """Quanto o qubit B coincide com o estado enviado: 1 quer dizer o mesmo estado."""
    base = 4 * q + 2 * a
    c, s = math.cos(math.radians(graus) / 2), math.sin(math.radians(graus) / 2)
    return abs(c * estado[base] + s * estado[base + 1]) ** 2


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--degrees', dest='graus', type=float, default=60.0)
    opt = cli.parse_args()
    alvo = math.sin(math.radians(opt.graus) / 2) ** 2
    print(f'estado enviado | giro de {opt.graus:g}° | P(1) = {alvo:.4f}')
    print('bits de Alice | chance | P(1) em B sem correção | correção | P(1) em B corrigido')
    media, menor = 0.0, 1.0
    for q, pq, resto in medir(preparar(opt.graus), 0, 3):
        for a, pa, final in medir(resto, 1, 3):
            sem = chance_de_um(final)
            corrigido = porta(final, X, 2, 3) if a else final
            corrigido = porta(corrigido, Z, 2, 3) if q else corrigido
            nome = ('X' if a else '') + ('Z' if q else '') or 'nenhuma'
            media += pq * pa * sem
            menor = min(menor, fidelidade(corrigido, q, a, opt.graus))
            print(f'{q}{a} | {pq * pa:.4f} | {sem:.4f} | {nome} | {chance_de_um(corrigido):.4f}')
    print(f'B sozinho, sem os bits de Alice | P(1) = {media:.4f}')
    print(f'menor coincidência entre B corrigido e o estado enviado | {menor:.4f}')


if __name__ == '__main__':
    main()
