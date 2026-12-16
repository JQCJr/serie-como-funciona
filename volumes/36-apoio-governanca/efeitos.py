"""Acompanhar os efeitos da regra: o grupo de controle e as contestações.

Uso: python3 efeitos.py effect   (o efeito do sinal, medido de dois jeitos)
     python3 efeitos.py appeal   (contestações, revisão e o que elas revelam)
"""

import argparse
import random

from comum import EFEITO_SINAL, LIMIAR, canal, todas, wilson

CONTESTA_INDEVIDO = 0.4   # chance de contestar quem pagou e não atrasaria
CONTESTA_DEVIDO = 0.1     # chance de contestar quem pagou e atrasaria
ACERTO_REVISOR = 0.85


def taxa(lista):
    k = sum(e['atrasou'] for e in lista)
    lo, hi = wilson(k, len(lista))
    return f'{k}/{len(lista)} = {k / len(lista):.3f} ({lo:.2f} a {hi:.2f})'


def modo_effect():
    t = todas()
    com = [e for e in t if e['sinal']]
    print('12 semanas | atraso, com intervalo de 95%')
    sem = [e for e in t if not e['sinal']]
    print(f'comparação ingênua | com sinal {taxa(com)}')
    print(f'                   | sem sinal {taxa(sem)}')
    alto = [e for e in t if e['pontuacao'] >= LIMIAR]
    ctl = [e for e in alto if e['controle']]
    pagaram = [e for e in alto if e['sinal']]
    print(f'mesma faixa de risco | com sinal {taxa(pagaram)}')
    print(f'                     | controle  {taxa(ctl)}')
    k1 = sum(e['atrasou'] for e in com) / len(com)
    k0 = sum(e['atrasou'] for e in ctl) / len(ctl)
    print(f'multiplicador estimado | {k1 / k0:.2f} | '
          f'o da simulação: {EFEITO_SINAL}')
    for nome in ('balcão', 'site'):
        n = sum(canal(e) == nome for e in ctl)
        print(f'controle na faixa de risco, {nome} | {n} encomendas')


def modo_appeal():
    linhas = {}
    for e in todas():
        if not e['sinal']:
            continue
        r = random.Random('contesta ' + e['id'])
        chance = CONTESTA_DEVIDO if e['atrasaria'] else CONTESTA_INDEVIDO
        if r.random() >= chance:
            continue
        acerta = r.random() < ACERTO_REVISOR
        revoga = (not e['atrasaria']) if acerta else e['atrasaria']
        g = linhas.setdefault(canal(e), [0, 0, 0, 0])
        g[0] += 1
        g[1] += revoga
        g[2] += revoga and not e['atrasaria']
        g[3] += 1
    t = todas()
    print('canal | sinais | indevidos, só na simulação | contestações | '
          'revogadas | revogadas e indevidas')
    for nome in ('balcão', 'site'):
        g = [e for e in t if e['sinal'] and canal(e) == nome]
        indevidos = sum(not e['atrasaria'] for e in g)
        c, rv, certo, _ = linhas.get(nome, [0, 0, 0, 0])
        print(f'{nome} | {len(g)} | {indevidos} | {c} | {rv} | {certo}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('effect', 'appeal'))
    {'effect': modo_effect, 'appeal': modo_appeal}[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
