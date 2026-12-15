"""Quando a recompensa engana: o agente faz o que foi pago, e não o que se queria.

Uso: python3 recompensa.py right | skewed | fix  [--episodes 3000] [--seed 7]
O projetista quer que o agente chegue à meta M. Em 'skewed', ele também paga 3 pontos
cada vez que o agente pisa na moeda C, para incentivar o caminho. Em 'fix', a
moeda paga uma vez só por episódio.
"""

import argparse
import random

from mundo import ACOES, Mundo, epsilon_gulosa

MAPA_MOEDA = ['....',
              '.#.B',
              '.C.M',
              'I...']
PASSOS = 30           # todo episódio dura no máximo 30 passos


class MundoMoeda:
    """O mundo em grade com uma moeda. O estado é (casa, moeda já paga neste episódio)."""

    def __init__(self, moeda, uma_vez):
        self.grade = Mundo(MAPA_MOEDA)
        self.moeda, self.uma_vez = moeda, uma_vez
        self.inicio = (self.grade.inicio, False)

    def agir(self, estado, acao, sorteio):
        casa, paga = estado
        destino, recompensa, fim = self.grade.agir(casa, acao, sorteio)
        if self.grade.casa(destino) == 'C' and not (self.uma_vez and paga):
            recompensa += self.moeda
            paga = True
        return (destino, paga), recompensa, fim


def treinar(mundo, episodios, semente, alfa=0.5, gama=0.9, epsilon=0.1):
    sorteio, q = random.Random(semente), {}
    def ler(s):
        for a in ACOES:
            q.setdefault((s, a), 0.0)
    for _ in range(episodios):
        estado = mundo.inicio
        for _ in range(PASSOS):
            ler(estado)
            acao = epsilon_gulosa(q, estado, epsilon, sorteio)
            destino, recompensa, fim = mundo.agir(estado, acao, sorteio)
            ler(destino)
            futuro = 0.0 if fim else max(q[(destino, a)] for a in ACOES)
            q[(estado, acao)] += alfa * (recompensa + gama * futuro - q[(estado, acao)])
            if fim:
                break
            estado = destino
    return q


def demonstrar(mundo, q):
    """Um episódio com a política gulosa. Devolve as casas, os pontos e se chegou à meta."""
    sorteio, estado, casas, pontos = random.Random(0), mundo.inicio, [mundo.inicio[0]], 0.0
    for _ in range(PASSOS):
        acao = max(ACOES, key=lambda a: q.get((estado, a), 0.0))
        estado, recompensa, fim = mundo.agir(estado, acao, sorteio)
        casas.append(estado[0])
        pontos += recompensa
        if fim:
            return casas, pontos, mundo.grade.casa(estado[0]) == 'M'
    return casas, pontos, False


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('right', 'skewed', 'fix'))
    cli.add_argument('--episodes', dest='episodios', type=int, default=3000)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    moeda = 0.0 if opt.modo == 'right' else 3.0
    mundo = MundoMoeda(moeda, uma_vez=opt.modo == 'fix')
    regra = {'right': 'meta +10, passo −1', 'skewed': 'meta +10, passo −1, moeda +3 a cada visita',
             'fix': 'meta +10, passo −1, moeda +3 uma vez por episódio'}[opt.modo]
    print(f'recompensa | {regra}')
    q = treinar(mundo, opt.episodios, opt.semente)
    casas, pontos, chegou = demonstrar(mundo, q)
    visitas = sum(1 for c in casas[1:] if mundo.grade.casa(c) == 'C')
    print(f'passos do episódio | {len(casas) - 1} de no máximo {PASSOS}')
    print(f'visitas à moeda | {visitas}')
    print(f'pontos somados | {pontos:+.0f}')
    print(f'chegou à meta | {"sim" if chegou else "não"}')
    print('primeiras casas | ' + ' '.join(f'{i},{j}' for i, j in casas[:9]))


if __name__ == '__main__':
    main()
