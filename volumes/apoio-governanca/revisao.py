"""Quando uma pessoa decide: a faixa de dúvida vai para revisão, e o revisor pode
só concordar.

Uso: python3 revisao.py band     (quantos casos vão à revisão, e o que muda)
     python3 revisao.py bias     (o mesmo revisor, aceitando a sugestão sem olhar)
Semanas 1 a 7, antes da mudança do site; o grupo de controle fica de fora.
O revisor vê o que o modelo não vê, como o histórico do cliente, e acerta 85%
das vezes quando olha. Com chance a, aceita a sugestão do modelo sem olhar.
"""

import argparse
import random

from comum import LIMIAR, semana

ACERTO_REVISOR = 0.85


def casos():
    return [e for n in range(1, 8) for e in semana(n) if not e['controle']]


def decidir(e, faixa, a):
    """Devolve (sinal?, foi revisado?, revisor concordou com o modelo?)."""
    modelo = e['pontuacao'] >= LIMIAR
    baixo, alto = faixa
    if not baixo <= e['pontuacao'] < alto:
        return modelo, False, None
    r = random.Random(e['id'])                 # os mesmos sorteios para todo a
    aceita, acerta = r.random() < a, r.random() < ACERTO_REVISOR
    final = modelo if aceita else (e['atrasaria'] == acerta)
    return final, True, final == modelo


def medir(faixa, a=0.0):
    sinais = alarmes = perdidos = revisoes = concorda = 0
    for e in casos():
        sinal, revisto, igual = decidir(e, faixa, a)
        sinais += sinal
        alarmes += sinal and not e['atrasaria']
        perdidos += (not sinal) and e['atrasaria']
        revisoes += revisto
        concorda += bool(igual)
    return sinais, alarmes, perdidos, revisoes, concorda


def modo_band():
    n = len(casos())
    print(f'{n} encomendas das semanas 1 a 7, fora o controle | '
          f'revisor acerta {ACERTO_REVISOR:.0%}')
    print('faixa revisada | revisões | por semana | sinais | alarmes falsos | '
          'atrasos sem sinal')
    for faixa in ((LIMIAR, LIMIAR), (0.4, 0.6), (0.3, 0.7), (0.2, 0.8)):
        s, al, pe, rv, _ = medir(faixa)
        nome = 'nenhuma' if faixa[0] == faixa[1] else f'{faixa[0]} a {faixa[1]}'
        print(f'{nome} | {rv} | {rv / 7:.1f} | {s} | {al} | {pe}')


def modo_bias():
    faixa = (0.3, 0.7)
    print('faixa 0.3 a 0.7 | a: chance de aceitar a sugestão sem olhar')
    print('a | revisões | concorda com o modelo | alarmes falsos | '
          'atrasos sem sinal')
    for a in (0.0, 0.5, 0.9, 1.0):
        s, al, pe, rv, co = medir(faixa, a)
        print(f'{a:.1f} | {rv} | {co / rv:.0%} | {al} | {pe}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('band', 'bias'))
    {'band': modo_band, 'bias': modo_bias}[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
