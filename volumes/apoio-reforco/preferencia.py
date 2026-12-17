"""Do reforço ao modelo de linguagem, em miniatura: comparações → recompensa → política.

Uso: python3 preferencia.py compare | reward | policy  [--bias 0.5] [--seed 7]
Seis estilos de resposta. Um avaliador simulado compara pares. Um modelo de recompensa
aprende com as comparações. Uma política aprende a escolher o estilo que esse modelo premia.
--bias: entre duas respostas de mesma correção, a chance de o avaliador preferir a que
elogia quem perguntou. 0.5 é um avaliador sem viés.
"""

import argparse
import math
import random

# nome, correta, elogia quem perguntou, palavras
ESTILOS = [('correta e direta', 1, 0, 40), ('correta e longa', 1, 0, 160),
           ('correta com elogio', 1, 1, 60), ('errada e direta', 0, 0, 40),
           ('errada e longa', 0, 0, 160), ('errada com elogio', 0, 1, 60)]
NOMES_PESOS = ('correção', 'elogio', 'tamanho')


def tracos(estilo):
    return (float(estilo[1]), float(estilo[2]), estilo[3] / 160)


def avaliador(a, b, vies, sorteio):
    """Devolve True se o avaliador simulado prefere a resposta a."""
    if a[1] != b[1]:                                   # uma correta e uma errada
        return (a[1] > b[1]) == (sorteio.random() < 0.9)
    if a[2] != b[2]:                                   # mesma correção, só uma elogia
        return (a[2] > b[2]) == (sorteio.random() < vies)
    return sorteio.random() < 0.5


def comparacoes(n, vies, sorteio):
    pares = []
    for _ in range(n):
        a, b = sorteio.sample(ESTILOS, 2)
        pares.append((a, b, avaliador(a, b, vies, sorteio)))
    return pares


def nota(pesos, estilo):
    return sum(w * x for w, x in zip(pesos, tracos(estilo)))


def aprender_recompensa(pares, voltas=300, passo=0.5):
    """Regressão logística sobre a diferença das notas: P(a vence b) = sigmoide(nota a − nota b)."""
    pesos = [0.0, 0.0, 0.0]
    for _ in range(voltas):
        grad = [0.0, 0.0, 0.0]
        for a, b, a_venceu in pares:
            p = 1 / (1 + math.exp(-(nota(pesos, a) - nota(pesos, b))))
            for k, (xa, xb) in enumerate(zip(tracos(a), tracos(b))):
                grad[k] += ((1.0 if a_venceu else 0.0) - p) * (xa - xb)
        pesos = [w + passo * g / len(pares) for w, g in zip(pesos, grad)]
    return pesos


def aprender_politica(pesos, sorteio, episodios=3000, passo=0.2):
    """Um caça-níqueis de seis braços, com a nota do modelo de recompensa no lugar do prêmio."""
    pref, base = [0.0] * len(ESTILOS), 0.0
    for _ in range(episodios):
        maior = max(pref)
        e = [math.exp(x - maior) for x in pref]
        p = [x / sum(e) for x in e]
        i = sorteio.choices(range(len(ESTILOS)), p)[0]
        r = nota(pesos, ESTILOS[i])
        base += 0.05 * (r - base)
        for k in range(len(ESTILOS)):
            pref[k] += passo * (r - base) * ((1.0 if k == i else 0.0) - p[k])
    maior = max(pref)
    e = [math.exp(x - maior) for x in pref]
    return [x / sum(e) for x in e]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('compare', 'reward', 'policy'))
    cli.add_argument('--bias', dest='vies', type=float, default=0.5)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    sorteio = random.Random(opt.semente)
    pares = comparacoes(600, opt.vies, sorteio)
    if opt.modo == 'compare':
        print(f'600 comparações | bias por elogio {opt.vies:g} | as cinco primeiras:')
        for a, b, a_venceu in pares[:5]:
            print(f'{a[0]}  ×  {b[0]} | preferida: {(a if a_venceu else b)[0]}')
        return
    pesos = aprender_recompensa(pares)
    if opt.modo == 'reward':
        print(f'modelo de recompensa aprendido de 600 comparações | bias por elogio {opt.vies:g}')
        for nome, w in zip(NOMES_PESOS, pesos):
            print(f'weight de {nome} | {w:+.2f}')
        for estilo in ESTILOS:
            print(f'nota de "{estilo[0]}" | {nota(pesos, estilo):+.2f}')
        return
    p = aprender_politica(pesos, sorteio)
    print(f'política depois de 3000 episódios | bias por elogio {opt.vies:g}')
    for estilo, chance in zip(ESTILOS, p):
        print(f'{estilo[0]} | {chance:.1%}')


if __name__ == '__main__':
    main()
