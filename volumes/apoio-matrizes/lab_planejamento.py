"""Planejamento de ensaios dos dois motores. Requer apenas Python 3."""
import argparse
from math import fsum, isfinite, sqrt
from random import Random
from statistics import stdev

BASE = ((1, 1),) * 4 + ((1, 0), (0, 1))
CONJUNTO = (1, 1)
CONTRASTE = (1, -1)
PLANOS = (("Base", None), ("Mais um conjunto", CONJUNTO), ("Mais um contraste", CONTRASTE))


def gram(linhas):
    """Armazena a matriz simétrica 2 por 2 pelos termos AA, AB e BB."""
    return (fsum(a*a for a, b in linhas), fsum(a*b for a, b in linhas),
            fsum(b*b for a, b in linhas))


def resolver(g, direita):
    """Resolve o pequeno sistema simétrico dos planos especificados no guia."""
    aa, ab, bb = g
    det = aa*bb - ab*ab
    if det <= 0:
        raise ValueError("O plano precisa de duas direções independentes.")
    x, y = direita
    return (bb*x-ab*y)/det, (aa*y-ab*x)/det


def erro_padrao(g, x, sigma):
    u, v = resolver(g, x)
    return sigma*sqrt(x[0]*u + x[1]*v)


def simular(repeticoes=4000, semente=73, sigma=0.2):
    if repeticoes < 2 or sigma < 0 or not isfinite(sigma):
        raise ValueError("Use ao menos 2 repetições e um desvio finito não negativo.")
    rng = Random(semente)
    planos = [BASE + ((extra,) if extra else ()) for _, extra in PLANOS]
    matrizes = [gram(plano) for plano in planos]
    estimativas = [[] for _ in planos]
    for _ in range(repeticoes):
        # Todos os planos partem das mesmas seis medições. Os dois ensaios
        # adicionais também compartilham a mesma realização do ruído.
        erros = [rng.gauss(0.0, sigma) for _ in range(len(BASE)+1)]
        for grupo, (linhas, g) in enumerate(zip(planos, matrizes)):
            alvos = [2*a + b + e for (a, b), e in zip(linhas, erros)]
            direita = (fsum(a*y for (a, _), y in zip(linhas, alvos)),
                       fsum(b*y for (_, b), y in zip(linhas, alvos)))
            wa, wb = resolver(g, direita)
            estimativas[grupo].append(wa-wb)
    return [(nome, erro_padrao(g, CONTRASTE, sigma), stdev(amostra),
             fsum(amostra)/len(amostra)) for (nome, _), g, amostra in
            zip(PLANOS, matrizes, estimativas)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repeats', dest='repeticoes', type=int, default=4000)
    parser.add_argument('--seed', dest='semente', type=int, default=73)
    parser.add_argument('--sigma', type=float, default=0.2, help='desvio do ruído em Wh')
    args = parser.parse_args()
    if args.repeticoes < 2 or args.sigma < 0 or not isfinite(args.sigma):
        parser.error('Use ao menos 2 repetições e um desvio finito não negativo.')
    print(f'Repetições: {args.repeticoes} | semente: {args.semente} | sigma: {args.sigma:g} Wh')
    print('Plano               DP teórico (Wh)   DP simulado (Wh)   Média prevista (Wh)')
    for nome, teoria, observado, media in simular(args.repeticoes, args.semente, args.sigma):
        print(f'{nome:20}   {teoria:11.6f}   {observado:16.6f}   {media:18.6f}')


if __name__ == '__main__':
    main()
