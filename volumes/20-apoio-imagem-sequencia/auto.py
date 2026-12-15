"""Autocodificador: comprimir uma imagem em poucos números e reconstruí-la.

Uso: python3 auto.py family | bottleneck | codes | path | anomaly | denoise
     [--epochs 800] [--seed 7]
As imagens: duas colunas largas em uma grade de 8 × 8, cada uma preenchida de baixo para cima
até uma altura de 0 a 8. São 81 imagens, e duas alturas bastam para descrever cada uma.
A rede: 64 entradas, um gargalo de poucos números, 64 saídas. O alvo é a própria entrada.
"""

import argparse
import random

from conta import sigmoide, soma
from imagens import LADO, figura, lado_a_lado

TAXA = 0.02


def colunas(a, b):
    """Coluna esquerda com altura a, coluna direita com altura b."""
    return [[1.0 if (j in (1, 2) and i >= LADO - a) or (j in (5, 6) and i >= LADO - b) else 0.0
             for j in range(LADO)] for i in range(LADO)]


def plano(img):
    return [v for linha in img for v in linha]


def grade(x):
    return [x[i * LADO:(i + 1) * LADO] for i in range(LADO)]


def familia(semente):
    """As 81 imagens, embaralhadas: 61 para treino e 20 que a rede nunca vê."""
    pares = [(a, b) for a in range(9) for b in range(9)]
    random.Random(semente).shuffle(pares)
    return pares[:61], pares[61:]


class Auto:
    def __init__(self, gargalo, sorteio):
        self.k = gargalo
        self.cod = [[sorteio.uniform(-0.1, 0.1) for _ in range(64)] for _ in range(gargalo)]
        self.bc = [0.0] * gargalo
        self.dec = [[sorteio.uniform(-0.1, 0.1) for _ in range(gargalo)] for _ in range(64)]
        self.bd = [0.0] * 64

    def codificar(self, x):
        """O código: uma soma pesada dos pontos, sem ativação."""
        return [soma(w[i] * x[i] for i in range(64)) + b for w, b in zip(self.cod, self.bc)]

    def decodificar(self, z):
        return [sigmoide(soma(w[n] * z[n] for n in range(self.k)) + b) for w, b in zip(self.dec, self.bd)]

    def aprender(self, entrada, alvo):
        """entrada e alvo são iguais, exceto em 'limpar', em que a entrada vem com ruído."""
        z = self.codificar(entrada)
        y = self.decodificar(z)
        dy = [y[i] - alvo[i] for i in range(64)]
        dz = [soma(dy[i] * self.dec[i][n] for i in range(64)) for n in range(self.k)]
        for i in range(64):
            for n in range(self.k):
                self.dec[i][n] -= TAXA * dy[i] * z[n]
            self.bd[i] -= TAXA * dy[i]
        for n in range(self.k):
            for i in range(64):
                if entrada[i]:
                    self.cod[n][i] -= TAXA * dz[n] * entrada[i]
            self.bc[n] -= TAXA * dz[n]


def erro(rede, x, alvo=None):
    """Quantos dos 64 pontos a reconstrução erra, depois de arredondar para aceso ou apagado."""
    y = rede.decodificar(rede.codificar(x))
    alvo = alvo or x
    return sum((y[i] > 0.5) != (alvo[i] > 0.5) for i in range(64))


def com_ruido(x, chance, sorteio):
    return [1.0 - v if sorteio.random() < chance else v for v in x]


def treinar(gargalo, epocas, semente, ruido=0.0):
    sorteio = random.Random(semente)
    treino, fora = familia(semente)
    rede = Auto(gargalo, sorteio)
    dados = [plano(colunas(a, b)) for a, b in treino]
    for _ in range(epocas):
        ordem = dados[:]
        sorteio.shuffle(ordem)
        for x in ordem:
            rede.aprender(com_ruido(x, ruido, sorteio) if ruido else x, x)
    return rede, dados, [plano(colunas(a, b)) for a, b in fora]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('family', 'bottleneck', 'codes', 'path', 'anomaly', 'denoise'))
    cli.add_argument('--epochs', dest='epocas', type=int, default=800)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()

    if opt.modo == 'family':
        lado_a_lado([colunas(2, 6), colunas(8, 0), colunas(5, 5)],
                    ['alturas 2 e 6', 'alturas 8 e 0', 'alturas 5 e 5'])
        print('imagens possíveis | 9 × 9 = 81 | números que descrevem cada uma | 2')
    elif opt.modo == 'bottleneck':
        print(f'61 imagens de treino, 20 fora do treino | {opt.epocas} epochs')
        print('números no gargalo | weights da rede | pontos errados por imagem, no treino | fora do treino')
        for k in (1, 2, 3):
            rede, dados, fora = treinar(k, opt.epocas, opt.semente)
            print(f'{k} | {64 * k * 2 + k + 64} | {sum(erro(rede, x) for x in dados) / len(dados):.2f}'
                  f' | {sum(erro(rede, x) for x in fora) / len(fora):.2f}')
    elif opt.modo == 'codes':
        rede, _, _ = treinar(2, opt.epocas, opt.semente)
        print('gargalo de 2 números | o código de nove imagens')
        print('altura esquerda | altura direita | código')
        for a in (0, 4, 8):
            for b in (0, 4, 8):
                z = rede.codificar(plano(colunas(a, b)))
                print(f'{a} | {b} | {z[0]:+.2f} {z[1]:+.2f}')
    elif opt.modo == 'path':
        rede, _, _ = treinar(2, opt.epocas, opt.semente)
        za, zb = rede.codificar(plano(colunas(1, 7))), rede.codificar(plano(colunas(7, 1)))
        print('do código de (1, 7) ao código de (7, 1), em linha reta, e o que o decodificador desenha')
        imgs = [grade(rede.decodificar([za[n] + t * (zb[n] - za[n]) for n in range(2)])) for t in (0, 0.25, 0.5, 0.75, 1)]
        lado_a_lado(imgs, ['início', 'um quarto', 'metade', 'três quartos', 'fim'])
    elif opt.modo == 'anomaly':
        rede, dados, fora = treinar(2, opt.epocas, opt.semente)
        print('rede treinada só com a família das duas colunas | pontos errados na reconstrução')
        print(f'imagens do treino, a pior das 61 | {max(erro(rede, x) for x in dados)}')
        print(f'imagens da família fora do treino, a pior das 20 | {max(erro(rede, x) for x in fora)}')
        sorteio = random.Random(opt.semente)
        casos = [('traço diagonal de 3 pontos', plano(figura('diagonal', 2, 2))),
                 ('coluna preenchida de cima para baixo', plano(colunas(5, 3)[::-1])),
                 ('colunas no lugar errado', plano([linha[1:] + linha[:1] for linha in colunas(5, 3)])),
                 ('pontos ao acaso, um em cada quatro', [1.0 if sorteio.random() < 0.25 else 0.0 for _ in range(64)])]
        for nome, x in casos:
            print(f'{nome} | {erro(rede, x)}')
    else:
        comum, _, fora = treinar(2, opt.epocas, opt.semente)
        com_treino_sujo, _, _ = treinar(2, opt.epocas, opt.semente, ruido=0.05)
        sorteio, antes, depois, depois_sujo, exemplo = random.Random(opt.semente + 1), 0, 0, 0, None
        for _ in range(10):                                   # dez sorteios de ruído por imagem
            for x in fora:
                suja = com_ruido(x, 0.05, sorteio)
                exemplo = exemplo or (suja, x)
                antes += sum(a != b for a, b in zip(suja, x))
                depois += erro(comum, suja, x)
                depois_sujo += erro(com_treino_sujo, suja, x)
        print('20 imagens fora do treino, 10 sorteios de ruído cada | cada ponto invertido com chance de 5%')
        print(f'pontos errados nas imagens sujas | {antes}')
        print(f'depois da rede treinada com entradas limpas | {depois}')
        print(f'depois da rede treinada com entradas sujas e alvo limpo | {depois_sujo}')
        suja, x = exemplo
        lado_a_lado([grade(suja), grade(comum.decodificar(comum.codificar(suja))), grade(x)],
                    ['entrada suja', 'saída da rede', 'original'])


if __name__ == '__main__':
    main()
