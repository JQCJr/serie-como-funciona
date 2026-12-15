"""A convolução, à mão: um filtro pequeno desliza sobre a imagem.

Uso: python3 convolucao.py filter | shift | stride | padding | pool | count

Copiado do laboratório do volume 20, sem mudanças.
"""

import argparse

from imagens import figura, lado_a_lado

# Responde a um traço vertical: coluna do meio positiva, vizinhas negativas.
VERTICAL = [[-1, 2, -1],
            [-1, 2, -1],
            [-1, 2, -1]]
HORIZONTAL = [[-1, -1, -1],
              [2, 2, 2],
              [-1, -1, -1]]


def convolver(img, filtro, passo=1, borda=0):
    """Mapa de características: em cada posição, a soma dos produtos entre o filtro e a janela."""
    if borda:
        largura = len(img[0]) + 2 * borda
        img = ([[0.0] * largura for _ in range(borda)]
               + [[0.0] * borda + linha + [0.0] * borda for linha in img]
               + [[0.0] * largura for _ in range(borda)])
    k = len(filtro)
    mapa = []
    for i in range(0, len(img) - k + 1, passo):
        linha = []
        for j in range(0, len(img[0]) - k + 1, passo):
            linha.append(sum(filtro[a][b] * img[i + a][j + b] for a in range(k) for b in range(k)))
        mapa.append(linha)
    return mapa


def relu(mapa):
    return [[v if v > 0 else 0.0 for v in linha] for linha in mapa]


def pool_max(mapa, lado=2):
    """Resume cada bloco de lado × lado pelo maior valor."""
    return [[max(mapa[i + a][j + b] for a in range(lado) for b in range(lado))
             for j in range(0, len(mapa[0]) - lado + 1, lado)]
            for i in range(0, len(mapa) - lado + 1, lado)]


def numero(v):
    return f'{v:2.0f}'


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('filter', 'shift', 'stride', 'padding', 'pool', 'count'))
    modo = cli.parse_args().modo
    img = figura('vertical', 2, 2)
    if modo == 'filter':
        lado_a_lado([img, VERTICAL], ['imagem 8 × 8', 'filtro 3 × 3'],
                    lambda v: '#' if v == 1.0 else '.' if v == 0.0 else numero(v))
        print()
        lado_a_lado([convolver(img, VERTICAL), convolver(img, HORIZONTAL)],
                    ['mapa do filtro vertical', 'mapa do filtro horizontal'], numero)
        print('maior resposta | vertical', numero(max(map(max, convolver(img, VERTICAL)))).strip(),
              '| horizontal', numero(max(map(max, convolver(img, HORIZONTAL)))).strip())
    elif modo == 'shift':
        outra = figura('vertical', 2, 5)
        lado_a_lado([img, outra], ['traço na coluna 2', 'traço na coluna 5'])
        print()
        lado_a_lado([relu(convolver(img, VERTICAL)), relu(convolver(outra, VERTICAL))],
                    ['mapa, com ReLU', 'mapa, com ReLU'], numero)
        print('o traço andou 3 colunas | a resposta 6 andou 3 colunas')
    elif modo == 'stride':
        for passo in (1, 2):
            mapa = convolver(img, VERTICAL, passo=passo)
            print(f'passo {passo} | mapa de {len(mapa)} × {len(mapa[0])}')
        outra = figura('vertical', 2, 3)
        lado_a_lado([relu(convolver(img, VERTICAL, passo=2)), relu(convolver(outra, VERTICAL, passo=2))],
                    ['passo 2, traço na coluna 2', 'passo 2, traço na coluna 3'], numero)
    elif modo == 'padding':
        for borda in (0, 1):
            mapa = convolver(img, VERTICAL, borda=borda)
            print(f'borda {borda} | imagem de 8 × 8 | mapa de {len(mapa)} × {len(mapa[0])}')
    elif modo == 'pool':
        img, outra = figura('vertical', 2, 1), figura('vertical', 2, 2)
        a, b = relu(convolver(img, VERTICAL)), relu(convolver(outra, VERTICAL))
        lado_a_lado([a, b], ['mapa, traço na coluna 1', 'mapa, traço na coluna 2'], numero)
        print()
        lado_a_lado([pool_max(a), pool_max(b)], ['depois do pool 2 × 2', 'depois do pool 2 × 2'], numero)
        print('maior valor do mapa inteiro |', numero(max(map(max, a))).strip(), 'e', numero(max(map(max, b))).strip())
    else:
        print('layer | conta | weights')
        print(f'densa, 64 entradas e 16 neurônios | 64 × 16 + 16 | {64 * 16 + 16}')
        print(f'convolucional, 4 filtros de 3 × 3 | 4 × 9 + 4 | {4 * 9 + 4}')
        print('densa, foto de 1000 × 1000 em cores e 1000 neurônios | 3.000.000 × 1000 | 3.000.000.000')
        print(f'convolucional, 64 filtros de 3 × 3 sobre 3 cores | 64 × 27 + 64 | {64 * 27 + 64}')


if __name__ == '__main__':
    main()
