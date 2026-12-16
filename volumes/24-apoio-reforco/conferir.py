"""Confere o laboratório: cada linha é uma afirmação do volume, testada de novo.

Uso: python3 conferir.py
"""

import random

import bandido
import corredor
import politica
import preferencia
import qlearning
import recompensa
import valor
from mundo import ACOES, PENHASCO, Mundo

TESTES = []


def teste(nome):
    def registrar(funcao):
        TESTES.append((nome, funcao))
        return funcao
    return registrar


def perto(a, b, folga=0.005):
    return abs(a - b) <= folga


@teste('corredor: A vale 0,9, B vale 1 e C, o fim, vale 0')
def _():
    return all(perto(x, y, 1e-9) for x, y in zip(corredor.valores(3, 0.9), (0.9, 1.0, 0.0)))


@teste('caça-níqueis: epsilon 0,1 ganha mais que 0 e que 1')
def _():
    g = {e: bandido.media_de_rodadas(e, 1000, 50)[0] for e in (0.0, 0.1, 1.0)}
    return g[0.1] > g[0.0] > g[1.0]


@teste('caça-níqueis: só explorar rende a média dos dez braços')
def _():
    return perto(bandido.media_de_rodadas(1.0, 1000, 200)[0], sum(bandido.MEDIAS) / 10, 0.05)


@teste('grade: o início vale 4,58 com gama 0,9')
def _():
    v, _ = valor.resolver(Mundo(), 0.9)
    return perto(v[(3, 0)], 4.58)


@teste('grade: o valor obedece à equação de Bellman em todas as casas')
def _():
    m = Mundo()
    v, _ = valor.resolver(m, 0.9)
    return all(perto(v[s], max(valor.q_de(m, v, s, a, 0.9) for a in ACOES), 1e-6)
               for s in m.estados if m.casa(s) not in 'MB')


@teste('grade: com escorregão de 0,2, o início vale 3,40')
def _():
    v, _ = valor.resolver(Mundo(escorrega=0.2), 0.9)
    return perto(v[(3, 0)], 3.40)


@teste('grade: as chances de cada transição somam 1')
def _():
    m = Mundo(escorrega=0.2)
    return all(perto(sum(t[0] for t in m.transicoes(s, a)), 1.0, 1e-12)
               for s in m.estados for a in ACOES)


@teste('Q-learning: sem o mapa, chega ao mesmo 4,58 no início')
def _():
    m = Mundo()
    q, _ = qlearning.treinar(m, 500, 0.5, 0.9, 0.1, 7)
    return perto(max(q[((3, 0), a)] for a in ACOES), 4.58)


@teste('Q-learning: o caminho guloso tem 4 passos')
def _():
    m = Mundo()
    q, _ = qlearning.treinar(m, 500, 0.5, 0.9, 0.1, 7)
    casas, chegou = qlearning.caminho(m, q)
    return chegou and len(casas) - 1 == 4


@teste('penhasco: Q-learning anda pela borda, em 13 passos')
def _():
    m = Mundo(PENHASCO, passo=-1.0, meta=-1.0, buraco=-100.0, buraco_volta=True)
    q, _ = qlearning.treinar(m, 500, 0.5, 1.0, 0.1, 7, 'q')
    casas, chegou = qlearning.caminho(m, q)
    return chegou and len(casas) - 1 == 13


@teste('penhasco: explorando, Sarsa rende mais que Q-learning')
def _():
    m = Mundo(PENHASCO, passo=-1.0, meta=-1.0, buraco=-100.0, buraco_volta=True)
    def fim(regra):
        return sum(sum(qlearning.treinar(m, 500, 0.5, 1.0, 0.1, s, regra)[1][-100:]) / 100
                   for s in range(10)) / 10
    return fim('sarsa') > fim('q')


@teste('política direta: as chances de cada estado somam 1')
def _():
    m = Mundo()
    pref, _ = politica.treinar(m, 200, 0.1, 0.9, 7, True)
    return all(perto(sum(politica.chances(pref, s)), 1.0, 1e-12) for s in m.estados)


@teste('política direta: com base, o retorno médio final passa de 6,5')
def _():
    _, somas = politica.treinar(Mundo(), 2000, 0.1, 0.9, 7, True)
    return sum(somas[-200:]) / 200 > 6.5


@teste('recompensa torta: o agente fica na moeda e não chega à meta')
def _():
    m = recompensa.MundoMoeda(3.0, False)
    _, _, chegou = recompensa.demonstrar(m, recompensa.treinar(m, 3000, 7))
    return not chegou


@teste('recompensa consertada: o agente pega a moeda uma vez e chega à meta')
def _():
    m = recompensa.MundoMoeda(3.0, True)
    casas, pontos, chegou = recompensa.demonstrar(m, recompensa.treinar(m, 3000, 7))
    return chegou and pontos == 10


@teste('preferências: sem bias, o weight do elogio fica perto de zero')
def _():
    pares = preferencia.comparacoes(600, 0.5, random.Random(7))
    return abs(preferencia.aprender_recompensa(pares)[1]) < 0.2


@teste('preferências: com bias 0,8, a política escolhe a resposta com elogio')
def _():
    sorteio = random.Random(7)
    pesos = preferencia.aprender_recompensa(preferencia.comparacoes(600, 0.8, sorteio))
    return preferencia.aprender_politica(pesos, sorteio)[2] > 0.9


def main():
    falhas = 0
    for nome, funcao in TESTES:
        ok = funcao()
        falhas += not ok
        print(f'{"ok   " if ok else "FALHA"} | {nome}')
    print(f'{len(TESTES) - falhas} de {len(TESTES)} conferências passaram')
    raise SystemExit(1 if falhas else 0)


if __name__ == '__main__':
    main()
