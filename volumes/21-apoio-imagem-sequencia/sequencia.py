"""Redes recorrentes: o estado, o gradiente que some e uma célula com porta.

Uso: python3 sequencia.py state | gradient | remember | gates
     [--distance 10] [--epochs 40] [--seed 7]
A tarefa de 'lembrar': a sequência começa com um sinal, +1 ou −1. Depois vêm passos de ruído.
No fim, a rede precisa dizer qual era o sinal do começo.
"""

import argparse
import math
import random

OCULTOS, TAXA, TETO = 3, 0.1, 1.0


def sigmoide(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def sequencias(n, distancia, semente):
    """Cada entrada tem dois canais: (sinal, ruído). O sinal só aparece no primeiro passo."""
    sorteio, pares = random.Random(semente), []
    for _ in range(n):
        sinal = sorteio.choice((-1.0, 1.0))
        xs = [(sinal, 0.0)] + [(0.0, sorteio.choice((-1.0, 1.0))) for _ in range(distancia - 1)]
        pares.append((xs, 1.0 if sinal > 0 else 0.0))
    return pares


def matriz(linhas, colunas, sorteio, escala):
    return [[sorteio.uniform(-escala, escala) for _ in range(colunas)] for _ in range(linhas)]


class Recorrente:
    """Com porta=False: estado novo = tanh(entrada e estado antigo, pesados).
    Com porta=True: uma porta f, entre 0 e 1, decide quanto do estado antigo fica."""

    def __init__(self, porta, sorteio, vies_porta=2.0):
        self.porta = porta
        self.wx, self.wh = matriz(OCULTOS, 2, sorteio, 0.5), matriz(OCULTOS, OCULTOS, sorteio, 0.5)
        self.b = [0.0] * OCULTOS
        self.fx, self.fh = matriz(OCULTOS, 2, sorteio, 0.5), matriz(OCULTOS, OCULTOS, sorteio, 0.5)
        self.bf = [vies_porta] * OCULTOS            # a porta começa quase aberta: sigmoide(2) = 0,88
        self.v = [sorteio.uniform(-0.5, 0.5) for _ in range(OCULTOS)]
        self.d = 0.0

    def frente(self, xs):
        h, passos = [0.0] * OCULTOS, []
        for x in xs:
            g = [math.tanh(self.wx[n][0] * x[0] + self.wx[n][1] * x[1] + self.b[n]
                           + sum(self.wh[n][m] * h[m] for m in range(OCULTOS)))
                 for n in range(OCULTOS)]
            if self.porta:
                f = [sigmoide(self.fx[n][0] * x[0] + self.fx[n][1] * x[1] + self.bf[n]
                              + sum(self.fh[n][m] * h[m] for m in range(OCULTOS)))
                     for n in range(OCULTOS)]
                novo = [f[n] * h[n] + (1 - f[n]) * g[n] for n in range(OCULTOS)]
            else:
                f, novo = None, g
            passos.append((x, h, g, f))
            h = novo
        y = sigmoide(sum(self.v[n] * h[n] for n in range(OCULTOS)) + self.d)
        return y, h, passos

    def gradientes(self, xs, alvo):
        """Backpropagation pelo tempo. Devolve os gradientes e o tamanho do gradiente no primeiro passo."""
        y, h, passos = self.frente(xs)
        dz = y - alvo
        G = {'wx': [[0.0, 0.0] for _ in range(OCULTOS)], 'wh': [[0.0] * OCULTOS for _ in range(OCULTOS)],
             'b': [0.0] * OCULTOS, 'fx': [[0.0, 0.0] for _ in range(OCULTOS)],
             'fh': [[0.0] * OCULTOS for _ in range(OCULTOS)], 'bf': [0.0] * OCULTOS,
             'v': [dz * h[n] for n in range(OCULTOS)], 'd': dz}
        dh = [dz * self.v[n] for n in range(OCULTOS)]
        for x, antes, g, f in reversed(passos):
            if self.porta:
                dg = [dh[n] * (1 - f[n]) * (1 - g[n] ** 2) for n in range(OCULTOS)]
                df = [dh[n] * (antes[n] - g[n]) * f[n] * (1 - f[n]) for n in range(OCULTOS)]
                volta = [dh[n] * f[n] for n in range(OCULTOS)]          # o caminho direto, pela porta
            else:
                dg = [dh[n] * (1 - g[n] ** 2) for n in range(OCULTOS)]
                df, volta = [0.0] * OCULTOS, [0.0] * OCULTOS
            for n in range(OCULTOS):
                G['wx'][n][0] += dg[n] * x[0]
                G['wx'][n][1] += dg[n] * x[1]
                G['b'][n] += dg[n]
                G['fx'][n][0] += df[n] * x[0]
                G['fx'][n][1] += df[n] * x[1]
                G['bf'][n] += df[n]
                for m in range(OCULTOS):
                    G['wh'][n][m] += dg[n] * antes[m]
                    G['fh'][n][m] += df[n] * antes[m]
            dh = [volta[m] + sum(dg[n] * self.wh[n][m] + df[n] * self.fh[n][m] for n in range(OCULTOS))
                  for m in range(OCULTOS)]
        perda = -math.log(y if alvo else 1 - y)
        return G, perda, math.sqrt(sum(v * v for v in dh))

    def aprender(self, xs, alvo):
        G, perda, _ = self.gradientes(xs, alvo)
        norma = math.sqrt(sum(v * v for nome in ('b', 'bf', 'v') for v in G[nome]) + G['d'] ** 2
                          + sum(v * v for nome in ('wx', 'wh', 'fx', 'fh') for linha in G[nome] for v in linha))
        corte = TAXA * min(1.0, TETO / norma) if norma else TAXA     # gradiente grande demais é encurtado
        for nome in ('wx', 'wh', 'fx', 'fh'):
            alvo_m = getattr(self, nome)
            for n, linha in enumerate(G[nome]):
                for m, v in enumerate(linha):
                    alvo_m[n][m] -= corte * v
        for nome in ('b', 'bf', 'v'):
            alvo_v = getattr(self, nome)
            for n, v in enumerate(G[nome]):
                alvo_v[n] -= corte * v
        self.d -= corte * G['d']
        return perda


def acerto(rede, pares):
    return sum((rede.frente(xs)[0] > 0.5) == (alvo > 0.5) for xs, alvo in pares) / len(pares)


def experimento(porta, distancia, epocas, semente):
    sorteio = random.Random(semente)
    rede = Recorrente(porta, sorteio)
    treino, teste = sequencias(100, distancia, semente + 100), sequencias(200, distancia, semente + 200)
    inicio = sum(rede.gradientes(xs, alvo)[2] for xs, alvo in treino) / len(treino)
    for _ in range(epocas):
        sorteio.shuffle(treino)
        for xs, alvo in treino:
            rede.aprender(xs, alvo)
    return rede, acerto(rede, teste), inicio


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('state', 'gradient', 'remember', 'gates'))
    cli.add_argument('--distance', dest='distancia', type=int, default=10)
    cli.add_argument('--epochs', dest='epocas', type=int, default=40)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()

    if opt.modo == 'state':
        print('estado novo = tanh(0,5 × estado antigo + entrada) | entradas: 1, 0, 0, 0, 0, 0')
        h = 0.0
        for t, x in enumerate((1.0, 0.0, 0.0, 0.0, 0.0, 0.0), 1):
            h = math.tanh(0.5 * h + x)
            print(f'passo {t} | entrada {x:.0f} | estado {h:.4f}')
    elif opt.modo == 'gradient':
        print('quanto uma mudança no primeiro estado altera o último | estado novo = weight × estado antigo')
        print('passos | weight 0,5 | weight 1,0 | weight 1,5')
        for passos in (1, 5, 10, 20, 50):
            print(f'{passos} | {0.5 ** passos:.2e} | {1.0 ** passos:.2e} | {1.5 ** passos:.2e}')
    elif opt.modo == 'remember':
        print(f'{opt.epocas} epochs | 100 sequências de treino, 200 de teste | 5 sementes')
        print('distância | célula | gradiente no começo, antes do treino | acerto médio | acima de 90%')
        for distancia in (2, 5, 10, 20):
            for porta, nome in ((False, 'simples'), (True, 'com porta')):
                r = [experimento(porta, distancia, opt.epocas, s) for s in range(5)]
                print(f'{distancia} | {nome} | {sum(x[2] for x in r) / 5:.1e} | {sum(x[1] for x in r) / 5:.1%}'
                      f' | {sum(x[1] > 0.9 for x in r)} de 5')
    else:
        rede, certo, _ = experimento(True, opt.distancia, opt.epocas, opt.semente)
        print(f'célula com porta | distância {opt.distancia} | acerto no teste {certo:.1%}')
        xs = [(1.0, 0.0)] + [(0.0, 1.0 if t % 2 else -1.0) for t in range(opt.distancia - 1)]
        _, _, passos = rede.frente(xs)
        print('passo | entrada | porta de cada unidade: quanto do estado antigo fica')
        for t, (x, _, _, f) in enumerate(passos, 1):
            if t <= 4 or t == len(passos):
                print(f'{t} | {"sinal" if t == 1 else "ruído"} | ' + ' '.join(f'{v:.2f}' for v in f))


if __name__ == '__main__':
    main()
