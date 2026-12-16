"""Difusão: sujar os dados com ruído, e treinar uma rede para desfazer um passo de cada vez.

Uso: python3 difusao.py noise | train | levels | generate | steps | guide | exaggerate | seeds
     [--iterations 60000] [--seed 7] [--hidden 64]
A rede recebe um ponto sujo, o número do passo e, às vezes, o grupo pedido. Devolve o ruído
que acha que foi somado. Tem uma camada oculta de 64 unidades.
As contas usam conta.py, para que o resultado seja o mesmo em qualquer computador.
"""

import argparse
import math
import random

from conta import normal, soma, suave, suave_derivada
from pontos import CENTROS, NOMES, amostra_real, cobertos, desenhar, grupo_de, medir, resumo

T = 50                                   # passos de ruído
BETA = [0.001 + (0.2 - 0.001) * t / (T - 1) for t in range(T)]     # quanto ruído entra em cada passo
ALFA = [1 - b for b in BETA]
RESTA = []                               # quanto do ponto original ainda resta depois de t passos
_r = 1.0
for _a in ALFA:
    _r *= _a
    RESTA.append(_r)
OCULTOS, ENTRADAS, TAXA = 64, 8, 0.01


def sujar(ponto, t, sorteio):
    """O ponto depois de t passos de ruído, em uma conta só, e o ruído usado."""
    ruido = (normal(sorteio), normal(sorteio))
    a, b = math.sqrt(RESTA[t - 1]), math.sqrt(1 - RESTA[t - 1])
    return (a * ponto[0] + b * ruido[0], a * ponto[1] + b * ruido[1]), ruido


def entrada(x, t, grupo):
    """Oito números: o ponto, três formas de dizer o passo e o grupo pedido (ou zeros)."""
    f = t / T
    g = [0.0, 0.0, 0.0]
    if grupo is not None:
        g[grupo] = 1.0
    return [x[0], x[1], f, 4 * f * (1 - f), 1 - 2 * f] + g


class Rede:
    def __init__(self, sorteio):
        self.w1 = [[normal(sorteio, 0, 0.5) for _ in range(ENTRADAS)] for _ in range(OCULTOS)]
        self.b1 = [0.0] * OCULTOS
        self.w2 = [[normal(sorteio, 0, 0.1) for _ in range(OCULTOS)] for _ in range(2)]
        self.b2 = [0.0, 0.0]

    def prever(self, e):
        h = [suave(soma(w[k] * e[k] for k in range(ENTRADAS)) + b) for w, b in zip(self.w1, self.b1)]
        return [soma(self.w2[o][n] * h[n] for n in range(OCULTOS)) + self.b2[o] for o in range(2)], h

    def aprender(self, e, ruido, taxa):
        """Um passo de descida: a loss é o quadrado da diferença entre o ruído previsto e o real."""
        y, h = self.prever(e)
        dy = [y[0] - ruido[0], y[1] - ruido[1]]
        for n in range(OCULTOS):
            dh = (dy[0] * self.w2[0][n] + dy[1] * self.w2[1][n]) * suave_derivada(h[n])
            self.w2[0][n] -= taxa * dy[0] * h[n]
            self.w2[1][n] -= taxa * dy[1] * h[n]
            w = self.w1[n]
            for k in range(ENTRADAS):
                w[k] -= taxa * dh * e[k]
            self.b1[n] -= taxa * dh
        self.b2[0] -= taxa * dy[0]
        self.b2[1] -= taxa * dy[1]
        return dy[0] * dy[0] + dy[1] * dy[1]


def treinar(iteracoes, semente):
    sorteio = random.Random(semente)
    rede, perdas = Rede(sorteio), []
    for i in range(iteracoes):
        ponto, grupo = amostra_real(sorteio)
        t = sorteio.randint(1, T)
        sujo, ruido = sujar(ponto, t, sorteio)
        if sorteio.random() < 0.2:           # em um quinto das vezes, a rede não vê o grupo
            grupo = None
        taxa = TAXA * (1 - 0.9 * i / iteracoes)   # a taxa cai ao longo do treino
        perdas.append(rede.aprender(entrada(sujo, t, grupo), ruido, taxa))
    return rede, perdas


def gerar(rede, sorteio, grupo=None, forca=0.0, caminho=None):
    """Do ruído puro a um ponto, em T passos. forca é o reforço do pedido."""
    x = (normal(sorteio), normal(sorteio))
    for t in range(T, 0, -1):
        if caminho is not None:
            caminho.append((t, x))
        r = rede.prever(entrada(x, t, grupo))[0]
        if forca and grupo is not None:
            livre = rede.prever(entrada(x, t, None))[0]
            r = [r[k] + forca * (r[k] - livre[k]) for k in range(2)]
        fator = BETA[t - 1] / math.sqrt(1 - RESTA[t - 1])
        x = tuple((x[k] - fator * r[k]) / math.sqrt(ALFA[t - 1]) for k in range(2))
        if t > 1:                            # repõe um pouco de ruído, menos no último passo
            x = tuple(x[k] + math.sqrt(BETA[t - 1]) * normal(sorteio) for k in range(2))
    if caminho is not None:
        caminho.append((0, x))
    return x


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('noise', 'train', 'levels', 'generate', 'steps', 'guide', 'exaggerate', 'seeds'))
    cli.add_argument('--iterations', dest='iteracoes', type=int, default=60000)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    cli.add_argument('--hidden', dest='ocultos', type=int, default=64)
    opt = cli.parse_args()
    global OCULTOS
    OCULTOS = opt.ocultos
    sorteio = random.Random(opt.semente + 1000)

    if opt.modo == 'noise':
        ponto = CENTROS[2]
        print(f'ponto original ({ponto[0]:+.2f}, {ponto[1]:+.2f}) | {T} passos de ruído')
        print('passo | resta do original | ruído acumulado | o ponto, em um sorteio')
        for t in (1, 5, 10, 20, 30, 50):
            sujo, _ = sujar(ponto, t, sorteio)
            print(f'{t} | {math.sqrt(RESTA[t - 1]):.3f} | {math.sqrt(1 - RESTA[t - 1]):.3f}'
                  f' | ({sujo[0]:+.2f}, {sujo[1]:+.2f})')
        return

    if opt.modo == 'seeds':
        print(f'{opt.iteracoes} iterações | 8 sementes | {OCULTOS} unidades ocultas | 600 pontos por semente')
        print('semente | plausíveis | fração em cada grupo | grupos cobertos')
        total = [0, 0, 0, 0]
        for semente in range(8):
            rede, _ = treinar(opt.iteracoes, semente)
            plaus, fr = medir([gerar(rede, sorteio) for _ in range(600)])
            total[cobertos(fr)] += 1
            print(f'{semente} | {plaus:.1%} | ' + ' '.join(f'{f:.0%}' for f in fr) + f' | {cobertos(fr)} de 3')
        print('sementes que cobriram 3, 2, 1 e 0 grupos |', total[3], total[2], total[1], total[0])
        return

    rede, perdas = treinar(opt.iteracoes, opt.semente)
    if opt.modo == 'train':
        print(f'{opt.iteracoes} iterações | semente {opt.semente} | loss: erro ao quadrado na previsão do ruído')
        bloco = opt.iteracoes // 5
        for i in range(0, opt.iteracoes, bloco):
            print(f'iterações {i + 1:>5} a {i + bloco:>5} | loss média {soma(perdas[i:i + bloco]) / bloco:.3f}')
        print('prever sempre zero daria loss 2.000')
    elif opt.modo == 'levels':
        print('loss da rede treinada, por faixa de passos | 3000 exemplos novos por faixa')
        print('passos | ruído acumulado, do começo ao fim da faixa | loss média')
        for a, b in ((1, 5), (6, 15), (16, 30), (31, 50)):
            erro = 0.0
            for _ in range(3000):
                ponto, grupo = amostra_real(sorteio)
                t = sorteio.randint(a, b)
                sujo, ruido = sujar(ponto, t, sorteio)
                y = rede.prever(entrada(sujo, t, grupo))[0]
                erro += (y[0] - ruido[0]) * (y[0] - ruido[0]) + (y[1] - ruido[1]) * (y[1] - ruido[1])
            print(f'{a} a {b} | {math.sqrt(1 - RESTA[a - 1]):.2f} a {math.sqrt(1 - RESTA[b - 1]):.2f} | {erro / 3000:.3f}')
    elif opt.modo == 'generate':
        pontos = [gerar(rede, sorteio) for _ in range(600)]
        print('600 pontos gerados, sem pedir grupo')
        desenhar(pontos)
        print(resumo(pontos))
    elif opt.modo == 'steps':
        caminho = []
        gerar(rede, sorteio, caminho=caminho)
        print('um ponto, do ruído ao dado | passo que falta | posição | grupo mais próximo e distância')
        for t, x in caminho:
            if t in (50, 40, 30, 20, 10, 5, 2, 0):
                g, d = grupo_de(x)
                print(f'{t:>2} | ({x[0]:+.2f}, {x[1]:+.2f}) | {NOMES[g]} {d:.2f}')
    elif opt.modo == 'exaggerate':
        print('pedido: grupo "cima", com centro na altura 2 | 300 pontos por linha')
        print('reforço | caíram em cima | altura média dos pontos')
        for forca in (0.0, 3.0, 10.0, 30.0):
            pts = [gerar(rede, sorteio, 2, forca) for _ in range(300)]
            print(f'{forca:g} | {medir(pts)[1][2]:.1%} | {soma(p[1] for p in pts) / len(pts):.2f}')
    else:
        print('pedido: grupo "cima", com centro em (0, 2) | 600 pontos por linha')
        print('reforço | caíram em cima | espalhamento para os lados | altura média')
        for forca in (None, 0.0, 1.0, 2.0, 3.0):
            pts = [gerar(rede, sorteio, None if forca is None else 2, forca or 0.0) for _ in range(600)]
            lados = math.sqrt(soma(p[0] * p[0] for p in pts) / len(pts))
            altura = soma(p[1] for p in pts) / len(pts)
            nome = 'sem pedido' if forca is None else f'{forca:g}'
            print(f'{nome} | {medir(pts)[1][2]:.1%} | {lados:.2f} | {altura:.2f}')


if __name__ == '__main__':
    main()
