"""Rede adversária: um gerador tenta enganar um discriminador, que tenta não ser enganado.

Uso: python3 gan.py train | seeds | draw  [--iterations 20000] [--seed 7] [--hidden 16] [--groups 3]
O gerador transforma dois números sorteados em um ponto. O discriminador recebe um ponto e
devolve a chance de ele ser dos dados. Cada rede tem uma camada oculta de 16 unidades.
As contas usam conta.py, para que o resultado seja o mesmo em qualquer computador.
"""

import argparse
import random

from conta import normal, sigmoide, soma, suave, suave_derivada
from pontos import CENTROS, amostra_real, cobertos, desenhar, medir, resumo

OCULTOS, TAXA = 16, 0.02


class Camadas:
    """Rede de 2 entradas, uma layer oculta com ativação suave e n saídas, sem ativação na saída."""

    def __init__(self, saidas, sorteio):
        self.w1 = [[normal(sorteio, 0, 0.7) for _ in range(2)] for _ in range(OCULTOS)]
        self.b1 = [0.0] * OCULTOS
        self.w2 = [[normal(sorteio, 0, 0.3) for _ in range(OCULTOS)] for _ in range(saidas)]
        self.b2 = [0.0] * saidas

    def frente(self, x):
        h = [suave(w[0] * x[0] + w[1] * x[1] + b) for w, b in zip(self.w1, self.b1)]
        return [soma(w[n] * h[n] for n in range(OCULTOS)) + b for w, b in zip(self.w2, self.b2)], h

    def volta(self, x, h, dy, taxa):
        """Corrige os weights (se taxa > 0) e devolve o gradiente em relação à entrada."""
        dh = [soma(dy[o] * self.w2[o][n] for o in range(len(dy))) * suave_derivada(h[n]) for n in range(OCULTOS)]
        dx = [soma(dh[n] * self.w1[n][k] for n in range(OCULTOS)) for k in range(2)]
        if taxa:
            for o in range(len(dy)):
                for n in range(OCULTOS):
                    self.w2[o][n] -= taxa * dy[o] * h[n]
                self.b2[o] -= taxa * dy[o]
            for n in range(OCULTOS):
                self.w1[n][0] -= taxa * dh[n] * x[0]
                self.w1[n][1] -= taxa * dh[n] * x[1]
                self.b1[n] -= taxa * dh[n]
        return dx


def treinar(iteracoes, semente, acompanhar=None):
    sorteio = random.Random(semente)
    gerador, juiz = Camadas(2, sorteio), Camadas(1, sorteio)
    for i in range(1, iteracoes + 1):
        # 1. O discriminador vê um ponto real (alvo 1) e um gerado (alvo 0).
        real, _ = amostra_real(sorteio)
        z = (normal(sorteio), normal(sorteio))
        falso, hg = gerador.frente(z)
        for ponto, alvo in ((real, 1.0), (falso, 0.0)):
            nota, hj = juiz.frente(ponto)
            juiz.volta(ponto, hj, [sigmoide(nota[0]) - alvo], TAXA)
        # 2. O gerador é corrigido para que o discriminador dê nota alta ao ponto gerado.
        nota, hj = juiz.frente(falso)
        dx = juiz.volta(falso, hj, [sigmoide(nota[0]) - 1.0], 0.0)   # o juiz não muda aqui
        gerador.volta(z, hg, dx, TAXA)
        if acompanhar and i % acompanhar[0] == 0:
            acompanhar[1](i, gerador, juiz, sorteio)
    return gerador, juiz, sorteio


def amostras(gerador, sorteio, n=600):
    return [tuple(gerador.frente((normal(sorteio), normal(sorteio)))[0]) for _ in range(n)]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('train', 'seeds', 'draw'))
    cli.add_argument('--iterations', dest='iteracoes', type=int, default=20000)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    cli.add_argument('--hidden', dest='ocultos', type=int, default=16)
    cli.add_argument('--groups', dest='grupos', type=int, default=3, choices=(2, 3), help='com 2, o grupo de cima sai dos dados')
    opt = cli.parse_args()
    global OCULTOS
    OCULTOS = opt.ocultos
    del CENTROS[opt.grupos:]
    if opt.modo == 'train':
        print(f'{opt.iteracoes} iterações | semente {opt.semente}')
        print('iteração | nota média que o discriminador dá a pontos gerados | pontos gerados')

        def linha(i, gerador, juiz, sorteio):
            pts = amostras(gerador, random.Random(i), 300)
            media = soma(sigmoide(juiz.frente(p)[0][0]) for p in pts) / len(pts)
            print(f'{i} | {media:.2f} | {resumo(pts)}')
        treinar(opt.iteracoes, opt.semente, (opt.iteracoes // 8, linha))
    elif opt.modo == 'seeds':
        print(f'{opt.iteracoes} iterações | 8 sementes | {OCULTOS} unidades ocultas | 600 pontos por semente')
        print('semente | plausíveis | fração em cada grupo | grupos cobertos')
        total = [0, 0, 0, 0]
        for semente in range(8):
            gerador, _, sorteio = treinar(opt.iteracoes, semente)
            plaus, fr = medir(amostras(gerador, sorteio))
            total[cobertos(fr)] += 1
            print(f'{semente} | {plaus:.1%} | ' + ' '.join(f'{f:.0%}' for f in fr) + f' | {cobertos(fr)} de {len(CENTROS)}')
        print('sementes que cobriram 3, 2, 1 e 0 grupos |', total[3], total[2], total[1], total[0])
        print('grupos nos dados |', len(CENTROS))
    else:
        gerador, _, sorteio = treinar(opt.iteracoes, opt.semente)
        pts = amostras(gerador, sorteio)
        print(f'600 pontos gerados | semente {opt.semente}')
        desenhar(pts)
        print(resumo(pts))


if __name__ == '__main__':
    main()
