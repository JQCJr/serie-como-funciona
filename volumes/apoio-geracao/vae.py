"""Autoencoder variacional: um codificador que devolve uma distribuição e um decodificador que gera.

Uso: python3 vae.py train | beta | draw  [--iterations 100000] [--seed 7] [--beta 1.0]
O codificador recebe um ponto e devolve a média e o log da variância de um código de 2 números.
O decodificador recebe um código e devolve um ponto. Para gerar, sorteia-se o código de uma
gaussiana padrão e só o decodificador trabalha. As duas redes são as Camadas de gan.py.
"""

import argparse
import random

from conta import exp, normal, soma
from gan import Camadas
from pontos import amostra_real, desenhar, medir, resumo

TAXA = 0.01


def passo(cod, dec, x, beta, sorteio, taxa=TAXA):
    """Um exemplo: codificar, sortear o código, decodificar, corrigir as duas redes.
    Devolve o erro de reconstrução e o termo KL, antes do peso beta."""
    (m1, m2, lv1, lv2), hc = cod.frente(x)
    s1, s2 = exp(lv1 / 2), exp(lv2 / 2)
    e1, e2 = normal(sorteio), normal(sorteio)
    z = (m1 + s1 * e1, m2 + s2 * e2)                 # o truque da reparametrização
    y, hd = dec.frente(z)
    dy = [y[0] - x[0], y[1] - x[1]]
    rec = (dy[0] * dy[0] + dy[1] * dy[1]) / 2
    kl = (m1 * m1 + m2 * m2 + s1 * s1 + s2 * s2 - lv1 - lv2 - 2) / 2
    dz = dec.volta(z, hd, dy, taxa)                   # gradiente que chega ao código
    dcod = [dz[0] + beta * m1, dz[1] + beta * m2,
            dz[0] * e1 * s1 / 2 + beta * (s1 * s1 - 1) / 2,
            dz[1] * e2 * s2 / 2 + beta * (s2 * s2 - 1) / 2]
    cod.volta(x, hc, dcod, taxa)
    return rec, kl


def treinar(iteracoes, semente, beta, acompanhar=None):
    sorteio = random.Random(semente)
    cod, dec = Camadas(4, sorteio), Camadas(2, sorteio)
    soma_rec = soma_kl = 0.0
    for i in range(1, iteracoes + 1):
        rec, kl = passo(cod, dec, amostra_real(sorteio)[0], beta, sorteio)
        soma_rec, soma_kl = soma_rec + rec, soma_kl + kl
        if acompanhar and i % acompanhar[0] == 0:
            acompanhar[1](i, soma_rec / acompanhar[0], soma_kl / acompanhar[0], dec)
            soma_rec = soma_kl = 0.0
    return cod, dec, sorteio


def gerar(dec, sorteio, n=600):
    return [tuple(dec.frente((normal(sorteio), normal(sorteio)))[0]) for _ in range(n)]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('train', 'beta', 'draw'))
    cli.add_argument('--iterations', dest='iteracoes', type=int, default=100000)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    cli.add_argument('--beta', type=float, default=1.0)
    opt = cli.parse_args()
    if opt.modo == 'train':
        print(f'{opt.iteracoes} iterações | semente {opt.semente} | beta {opt.beta}')
        print('iteração | erro de reconstrução | termo KL | 300 pontos gerados: plausíveis, grupos')

        def linha(i, rec, kl, dec):
            plaus, fr = medir(gerar(dec, random.Random(i), 300))
            print(f'{i} | {rec:.3f} | {kl:.3f} | {plaus:.1%} | {sum(f >= 0.1 for f in fr)} de 3')
        treinar(opt.iteracoes, opt.semente, opt.beta, (opt.iteracoes // 5, linha))
    elif opt.modo == 'beta':
        print(f'{opt.iteracoes} iterações | semente {opt.semente} | 600 pontos gerados por linha')
        print('beta | erro de reconstrução | termo KL | plausíveis | fração em cada grupo | grupos cobertos')
        teste = random.Random(99)
        dados = [amostra_real(teste)[0] for _ in range(300)]
        for beta in (0.01, 0.1, 1.0, 4.0):
            cod, dec, sorteio = treinar(opt.iteracoes, opt.semente, beta)
            r = [passo(cod, dec, x, beta, sorteio, taxa=0.0) for x in dados]   # medir sem corrigir
            plaus, fr = medir(gerar(dec, sorteio))
            print(f'{beta} | {soma(a for a, _ in r) / len(r):.3f} | {soma(b for _, b in r) / len(r):.3f} | '
                  f'{plaus:.1%} | ' + ' '.join(f'{f:.0%}' for f in fr) + f' | {sum(f >= 0.1 for f in fr)} de 3')
    else:
        _, dec, sorteio = treinar(opt.iteracoes, opt.semente, opt.beta)
        pts = gerar(dec, sorteio)
        print(f'600 pontos gerados | semente {opt.semente} | beta {opt.beta}')
        desenhar(pts)
        print(resumo(pts))


if __name__ == '__main__':
    main()
