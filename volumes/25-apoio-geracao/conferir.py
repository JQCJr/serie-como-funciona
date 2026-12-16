"""Confere o laboratório: cada linha é uma afirmação do volume, testada de novo.

Uso: python3 conferir.py     Leva cerca de doze segundos: treina um gerador de cada tipo.
"""

import math
import random

import conta
import difusao
import gan
import vae
from pontos import amostra_real, cobertos, medir

TESTES = []


def teste(nome):
    def registrar(funcao):
        TESTES.append((nome, funcao))
        return funcao
    return registrar


@teste('dados: mais de 98% dos pontos reais são plausíveis, e os três grupos aparecem')
def _():
    s = random.Random(7)
    plaus, fr = medir([amostra_real(s)[0] for _ in range(600)])
    return plaus > 0.98 and cobertos(fr) == 3


@teste('contas: exp e log de conta.py concordam com os do módulo math até a 12ª casa')
def _():
    s = random.Random(1)
    for _ in range(2000):
        x = s.uniform(-20, 20)
        if abs(conta.exp(x) - math.exp(x)) > 1e-12 * math.exp(x) or abs(conta.log(x * x + 1e-9) - math.log(x * x + 1e-9)) > 1e-12:
            return False
    return True


@teste('gaussiana: menos de 30% dos pontos gerados são plausíveis')
def _():
    s = random.Random(7)
    return medir([(conta.normal(s, 0.04, 1.69), conta.normal(s, -0.08, 1.42)) for _ in range(600)])[0] < 0.3


@teste('ruído: depois de 50 passos, resta menos de 7% do ponto original')
def _():
    return math.sqrt(difusao.RESTA[-1]) < 0.07


@teste('ruído: a cada passo, resta menos do ponto original')
def _():
    return all(a > b for a, b in zip(difusao.RESTA, difusao.RESTA[1:]))


@teste('difusão: o gradiente do programa confere com o gradiente medido')
def _():
    rede = difusao.Rede(random.Random(3))
    e, ruido = difusao.entrada((0.4, -1.1), 20, 1), (0.3, -0.8)
    y, h = rede.prever(e)
    dy = [y[0] - ruido[0], y[1] - ruido[1]]
    previsto = (dy[0] * rede.w2[0][5] + dy[1] * rede.w2[1][5]) * conta.suave_derivada(h[5]) * e[0]

    def perda():
        p = rede.prever(e)[0]
        return ((p[0] - ruido[0]) ** 2 + (p[1] - ruido[1]) ** 2) / 2
    original = rede.w1[5][0]
    rede.w1[5][0] = original + 1e-5
    mais = perda()
    rede.w1[5][0] = original - 1e-5
    menos = perda()
    rede.w1[5][0] = original
    return abs((mais - menos) / 2e-5 - previsto) < 1e-6


REDE = {}


def rede_treinada():
    if not REDE:
        REDE['r'] = difusao.treinar(60000, 7)[0]
    return REDE['r']


@teste('difusão: cobre os três grupos, com mais de 70% de pontos plausíveis')
def _():
    s = random.Random(1007)
    plaus, fr = medir([difusao.gerar(rede_treinada(), s) for _ in range(600)])
    return plaus > 0.7 and cobertos(fr) == 3


@teste('difusão: pedindo o grupo de cima, mais de 90% dos pontos caem nele')
def _():
    s = random.Random(5)
    return medir([difusao.gerar(rede_treinada(), s, 2) for _ in range(300)])[1][2] > 0.9


@teste('orientação: com reforço 2, menos espalhamento para os lados que com reforço 0')
def _():
    def lados(forca):
        s = random.Random(5)
        pts = [difusao.gerar(rede_treinada(), s, 2, forca) for _ in range(300)]
        return math.sqrt(sum(p[0] * p[0] for p in pts) / len(pts))
    return lados(2.0) < lados(0.0)


@teste('VAE: com beta 1, cobre os três grupos; com beta 4, nenhum ponto gerado é plausível')
def _():
    resultado = []
    for beta in (1.0, 4.0):
        _, dec, s = vae.treinar(30000, 7, beta)
        resultado.append(medir(vae.gerar(dec, s)))
    (p1, f1), (p4, _) = resultado
    return cobertos(f1) == 3 and p1 > 0.6 and p4 == 0.0


@teste('rede adversária: com a semente 4, o gerador deixa um grupo de fora')
def _():
    gerador, _, s = gan.treinar(20000, 4)
    return cobertos(medir(gan.amostras(gerador, s))[1]) == 2


@teste('rede adversária: com a semente 0, cobre os três grupos')
def _():
    gerador, _, s = gan.treinar(20000, 0)
    return cobertos(medir(gan.amostras(gerador, s))[1]) == 3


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
