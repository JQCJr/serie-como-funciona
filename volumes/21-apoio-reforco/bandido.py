"""O caça-níqueis de vários braços: explorar ou aproveitar.

Uso: python3 bandido.py arms | compare [--steps 1000] [--runs 200] | optimistic
Cada braço paga um valor sorteado em torno de uma média fixa, que o agente não conhece.
"""

import argparse
import random

MEDIAS = [0.2, -0.8, 1.5, 0.4, 1.2, -1.5, -0.2, 1.0, 0.6, -0.6]


def rodada(epsilon, passos, sorteio, inicial=0.0):
    """Devolve a recompensa de cada passo e se o braço escolhido era o melhor."""
    estimativa = [inicial] * len(MEDIAS)
    vezes = [0] * len(MEDIAS)
    melhor = MEDIAS.index(max(MEDIAS))
    ganhos, acertos = [], []
    for _ in range(passos):
        if sorteio.random() < epsilon:
            braco = sorteio.randrange(len(MEDIAS))
        else:
            topo = max(estimativa)
            braco = sorteio.choice([i for i, e in enumerate(estimativa) if e == topo])
        ganho = sorteio.gauss(MEDIAS[braco], 1.0)
        vezes[braco] += 1
        estimativa[braco] += (ganho - estimativa[braco]) / vezes[braco]   # média corrente
        ganhos.append(ganho)
        acertos.append(braco == melhor)
    return ganhos, acertos


def media_de_rodadas(epsilon, passos, rodadas, inicial=0.0):
    sorteio = random.Random(2026)
    total, certos, fim = 0.0, 0, 0
    for _ in range(rodadas):
        ganhos, acertos = rodada(epsilon, passos, sorteio, inicial)
        total += sum(ganhos) / passos
        certos += sum(acertos)
        fim += sum(acertos[-100:])
    return total / rodadas, certos / (rodadas * passos), fim / (rodadas * 100)


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('arms', 'compare', 'optimistic'))
    cli.add_argument('--steps', dest='passos', type=int, default=1000)
    cli.add_argument('--runs', dest='rodadas', type=int, default=200)
    opt = cli.parse_args()
    if opt.modo == 'arms':
        print('braço | pagamento médio')
        for i, m in enumerate(MEDIAS):
            print(f'{i} | {m:+.1f}' + (' | o melhor' if m == max(MEDIAS) else ''))
    elif opt.modo == 'compare':
        print(f'{opt.rodadas} rodadas de {opt.passos} passos | o melhor braço paga 1.5 em média')
        print('epsilon | ganho médio por passo | escolheu o melhor | nos últimos 100 passos')
        for epsilon in (0.0, 0.01, 0.1, 0.5, 1.0):
            ganho, certo, fim = media_de_rodadas(epsilon, opt.passos, opt.rodadas)
            print(f'{epsilon:g} | {ganho:.3f} | {certo:.1%} | {fim:.1%}')
    else:
        print('sem exploração, epsilon 0 | estimativa inicial | ganho médio | escolheu o melhor')
        for inicial in (0.0, 5.0):
            ganho, certo, _ = media_de_rodadas(0.0, opt.passos, opt.rodadas, inicial)
            print(f'{inicial:g} | {ganho:.3f} | {certo:.1%}')


if __name__ == '__main__':
    main()
