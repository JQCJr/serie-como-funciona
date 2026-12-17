"""k-médias: agrupar encomendas parecidas sem olhar para nenhum alvo.

Execute: python3 grupos.py groups
"""

import argparse
import random
from collections import Counter
from math import dist
from statistics import mean
from base import SEMENTE, aprender_escala, bruto, ler, padronizar


def agrupar(pontos, k, semente=SEMENTE, voltas=100):
    """Alterna dois passos: cada ponto vai ao centro mais próximo; cada centro vai à média."""
    centros = random.Random(semente).sample(pontos, k)
    for _ in range(voltas):
        grupo = [min(range(k), key=lambda c: dist(p, centros[c])) for p in pontos]
        novos = []
        for c in range(k):
            membros = [p for p, g in zip(pontos, grupo) if g == c]
            novos.append([mean(col) for col in zip(*membros)] if membros else centros[c])
        if novos == centros:
            break
        centros = novos
    return centros, grupo


def inercia(pontos, centros, grupo):
    """Soma dos quadrados das distâncias de cada ponto ao centro do seu grupo."""
    return sum(dist(p, centros[g]) ** 2 for p, g in zip(pontos, grupo))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=('k', 'groups', 'seeds'))
    modo = cli.parse_args().modo
    linhas = ler()
    escala = aprender_escala(linhas)
    # Só páginas e preço, padronizados: duas colunas cabem em um desenho.
    pontos = [padronizar(bruto(r), escala)[:2] for r in linhas]
    if modo == 'k':
        print('k | inércia | queda em relação ao k anterior')
        antes = None
        for k in range(1, 9):
            valor = inercia(pontos, *agrupar(pontos, k))
            queda = '-' if antes is None else f'{100 * (antes - valor) / antes:.1f}%'
            print(f'{k} | {valor:.1f} | {queda}')
            antes = valor
    elif modo == 'groups':
        centros, grupo = agrupar(pontos, 3)
        print('grupo | encomendas | páginas, média | preço, média | gênero mais comum | média de dias')
        for c in range(3):
            membros = [r for r, g in zip(linhas, grupo) if g == c]
            genero, n = Counter(r['genero'] for r in membros).most_common(1)[0]
            print(
                f'{c + 1} | {len(membros)} | {mean(int(r["paginas"]) for r in membros):.0f} | '
                f'{mean(int(r["preco_centavos"]) for r in membros):.0f} | {genero}, {n} | '
                f'{mean(int(r["dias_ate_retirada"]) for r in membros):.4f}'
            )
    else:
        print('semente | inércia com k = 4 | tamanhos dos grupos')
        for semente in (1, 2, 3, 4, 5):
            centros, grupo = agrupar(pontos, 4, semente)
            tamanhos = sorted(Counter(grupo).values())
            print(f'{semente} | {inercia(pontos, centros, grupo):.1f} | {tamanhos}')


if __name__ == '__main__':
    main()
