"""Acompanhar os efeitos da regra: o grupo de controle e as contestações.

Uso: python3 efeitos.py effect   (o efeito do sinal, medido de dois jeitos)
     python3 efeitos.py appeal   (contestações, revisão e o que elas revelam)
     python3 efeitos.py groups   (os erros por canal e gênero do livro)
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


def grupo(e):
    return f'{canal(e)}, ' + ('Técnico' if e['tecnico'] else 'outros')


def contestacoes(chave=canal):
    """Por canal, ou pela chave dada: contestações, revogadas, revogadas e
    indevidas, e indevidas que o revisor negou."""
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
        g = linhas.setdefault(chave(e), [0, 0, 0, 0])
        g[0] += 1
        g[1] += revoga
        g[2] += revoga and not e['atrasaria']
        g[3] += not revoga and not e['atrasaria']
    return linhas


def modo_appeal():
    linhas = contestacoes()
    t = todas()
    print('indevido: pagou sinal e não atrasaria; só a simulação sabe')
    print('canal | sinais | indevidos | contestações | revogadas | '
          'revogadas indevidas | negadas indevidas')
    for nome in ('balcão', 'site'):
        g = [e for e in t if e['sinal'] and canal(e) == nome]
        indevidos = sum(not e['atrasaria'] for e in g)
        c, rv, certo, negadas = linhas.get(nome, [0, 0, 0, 0])
        print(f'{nome} | {len(g)} | {indevidos} | {c} | {rv} | {certo} | {negadas}')


def modo_groups():
    linhas = contestacoes(grupo)
    t = todas()
    print('12 semanas | indevido: pagou sinal e não atrasaria, só na simulação')
    print('indevidos, em % dos sinais e em % dos pontuais, os que não atrasariam')
    print('grupo | encomendas | sinais | indevidos | dos sinais | dos pontuais | '
          'contestações')
    for nome in ('balcão, Técnico', 'balcão, outros', 'site, Técnico',
                 'site, outros'):
        g = [e for e in t if grupo(e) == nome]
        s = [e for e in g if e['sinal']]
        indevidos = sum(not e['atrasaria'] for e in s)
        parte = f'{indevidos / len(s):.0%}' if s else '-'
        pontuais = sum(not e['atrasaria'] for e in g)
        c = linhas.get(nome, [0, 0, 0, 0])[0]
        print(f'{nome} | {len(g)} | {len(s)} | {indevidos} | {parte} | '
              f'{indevidos / pontuais:.1%} | {c}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('effect', 'appeal', 'groups'))
    modos = {'effect': modo_effect, 'appeal': modo_appeal, 'groups': modo_groups}
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
