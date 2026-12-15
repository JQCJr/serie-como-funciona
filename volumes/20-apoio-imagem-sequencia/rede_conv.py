"""Uma rede convolucional pequena e uma rede densa, treinadas nas mesmas imagens.

Uso: python3 rede_conv.py train | shift | filters  [--epochs 20] [--seed 7]
A rede convolucional: 4 filtros de 3 × 3, ReLU, o maior valor de cada mapa, uma camada de saída.
A rede densa: 64 entradas, 16 neurônios com ReLU, uma camada de saída.
"""

import argparse
import math
import random

from imagens import CLASSES, conjunto, figura, posicoes

FILTROS, OCULTOS, TAXA = 4, 16, 0.05


def softmax(z):
    m = max(z)
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


class Convolucional:
    def __init__(self, sorteio):
        self.w = [[[sorteio.uniform(-0.5, 0.5) for _ in range(3)] for _ in range(3)] for _ in range(FILTROS)]
        self.b = [0.0] * FILTROS
        self.v = [[sorteio.uniform(-0.5, 0.5) for _ in range(FILTROS)] for _ in CLASSES]
        self.d = [0.0] * len(CLASSES)

    def pesos(self):
        return FILTROS * 9 + FILTROS + len(CLASSES) * FILTROS + len(CLASSES)

    def frente(self, img):
        """Devolve as chances e, por filtro, o maior valor do mapa e onde ele está."""
        maiores, onde = [], []
        for f in range(FILTROS):
            w, melhor, pos = self.w[f], 0.0, None            # começar em 0 já aplica a ReLU
            for i in range(6):
                for j in range(6):
                    soma = self.b[f]
                    for a in range(3):
                        linha, wa = img[i + a], w[a]
                        soma += wa[0] * linha[j] + wa[1] * linha[j + 1] + wa[2] * linha[j + 2]
                    if soma > melhor:
                        melhor, pos = soma, (i, j)
            maiores.append(melhor)
            onde.append(pos)
        z = [sum(self.v[c][f] * maiores[f] for f in range(FILTROS)) + self.d[c]
             for c in range(len(CLASSES))]
        return softmax(z), maiores, onde

    def aprender(self, img, classe):
        p, maiores, onde = self.frente(img)
        dz = [p[c] - (1.0 if c == classe else 0.0) for c in range(len(CLASSES))]
        dm = [sum(dz[c] * self.v[c][f] for c in range(len(CLASSES)))
              for f in range(FILTROS)]
        for c in range(len(CLASSES)):
            for f in range(FILTROS):
                self.v[c][f] -= TAXA * dz[c] * maiores[f]
            self.d[c] -= TAXA * dz[c]
        for f in range(FILTROS):
            if onde[f] is None:                      # o filtro não respondeu em lugar nenhum
                continue
            i, j = onde[f]                           # só a janela vencedora recebe gradiente
            for a in range(3):
                for b in range(3):
                    self.w[f][a][b] -= TAXA * dm[f] * img[i + a][j + b]
            self.b[f] -= TAXA * dm[f]
        return -math.log(p[classe])


class Densa:
    def __init__(self, sorteio):
        self.w = [[sorteio.uniform(-0.2, 0.2) for _ in range(64)] for _ in range(OCULTOS)]
        self.b = [0.0] * OCULTOS
        self.v = [[sorteio.uniform(-0.5, 0.5) for _ in range(OCULTOS)] for _ in CLASSES]
        self.d = [0.0] * len(CLASSES)

    def pesos(self):
        return OCULTOS * 64 + OCULTOS + len(CLASSES) * OCULTOS + len(CLASSES)

    def frente(self, img):
        x = [v for linha in img for v in linha]
        acesos = [k for k, v in enumerate(x) if v]
        h = [max(0.0, sum(w[k] * x[k] for k in acesos) + b) for w, b in zip(self.w, self.b)]
        z = [sum(self.v[c][n] * h[n] for n in range(OCULTOS)) + self.d[c] for c in range(len(CLASSES))]
        return softmax(z), h, (x, acesos)

    def aprender(self, img, classe):
        p, h, (x, acesos) = self.frente(img)
        dz = [p[c] - (1.0 if c == classe else 0.0) for c in range(len(CLASSES))]
        dh = [sum(dz[c] * self.v[c][n] for c in range(len(CLASSES))) if h[n] > 0 else 0.0 for n in range(OCULTOS)]
        for c in range(len(CLASSES)):
            for n in range(OCULTOS):
                self.v[c][n] -= TAXA * dz[c] * h[n]
            self.d[c] -= TAXA * dz[c]
        for n in range(OCULTOS):
            for k in acesos:                                  # peso de ponto apagado não muda
                self.w[n][k] -= TAXA * dh[n] * x[k]
            self.b[n] -= TAXA * dh[n]
        return -math.log(p[classe])


def acerto(rede, pares):
    certos = 0
    for img, classe in pares:
        p = rede.frente(img)[0]
        certos += p.index(max(p)) == classe
    return certos / len(pares)


def treinar(rede, pares, epocas, sorteio):
    perdas = []
    for _ in range(epocas):
        ordem = pares[:]
        sorteio.shuffle(ordem)
        perdas.append(sum(rede.aprender(img, classe) for img, classe in ordem) / len(ordem))
    return perdas


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('train', 'shift', 'filters'))
    cli.add_argument('--epochs', dest='epocas', type=int, default=20)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    sorteio = random.Random(opt.semente)
    conv, densa = Convolucional(sorteio), Densa(sorteio)

    if opt.modo == 'shift':
        treino = conjunto(300, 1, colunas=range(0, 4))
        teste_igual = conjunto(200, 2, colunas=range(0, 4))
        teste_outro = conjunto(200, 3, colunas=range(4, 8))
        print('treino: 300 imagens com o traço nas colunas 0 a 3 |', opt.epocas, 'epochs')
        print('rede | weights | acerto, colunas 0 a 3 | acerto, colunas 4 a 7')
        for nome, rede in (('convolucional', conv), ('densa', densa)):
            treinar(rede, treino, opt.epocas, sorteio)
            print(f'{nome} | {rede.pesos()} | {acerto(rede, teste_igual):.1%} | {acerto(rede, teste_outro):.1%}')
        erros = {}
        for c, nome in enumerate(CLASSES):                    # todas as posições novas, uma a uma
            for i, j in posicoes(nome, range(4, 8)):
                p = conv.frente(figura(nome, i, j))[0]
                if p.index(max(p)) != c:
                    erros.setdefault((nome, j), 0)
                    erros[(nome, j)] += 1
        print('erros da convolucional nas posições novas, por classe e coluna de início:')
        print(', '.join(f'{nome} na coluna {j}: {n}' for (nome, j), n in sorted(erros.items())) or 'nenhum')
        maiores = conv.frente(figura('vertical', 2, 2))[1]
        f = maiores.index(max(maiores))                       # o filtro que mais responde ao traço vertical
        somas = [sum(conv.w[f][a][b] for a in range(3)) for b in range(3)]
        print('filtro que mais responde ao traço vertical | soma dos weights por coluna da janela | '
              + ' '.join(f'{v:+.1f}' for v in somas))
        return

    treino, teste = conjunto(300, 1), conjunto(200, 2)
    if opt.modo == 'train':
        print('treino: 300 imagens, traço em qualquer posição | teste: 200 imagens |', opt.epocas, 'epochs')
        print('rede | weights | loss na epoch 1 | loss na última | acerto no treino | acerto no teste')
        for nome, rede in (('convolucional', conv), ('densa', densa)):
            perdas = treinar(rede, treino, opt.epocas, sorteio)
            print(f'{nome} | {rede.pesos()} | {perdas[0]:.3f} | {perdas[-1]:.3f}'
                  f' | {acerto(rede, treino):.1%} | {acerto(rede, teste):.1%}')
        return

    treinar(conv, treino, opt.epocas, sorteio)
    exemplos = [figura('vertical', 2, 3), figura('horizontal', 3, 2), figura('diagonal', 2, 2)]
    print('os 4 filtros aprendidos, e o maior valor que cada um dá a um traço de cada classe')
    for f in range(FILTROS):
        print(f'filtro {f + 1}')
        for linha in conv.w[f]:
            print('   ' + ' '.join(f'{v:+.1f}' for v in linha))
        respostas = [conv.frente(img)[1][f] for img in exemplos]
        print('   ' + ' | '.join(f'{nome} {r:.1f}' for nome, r in zip(CLASSES, respostas)))


if __name__ == '__main__':
    main()
