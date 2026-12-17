"""Os modelos de base do volume nas 4.227 séries diárias da competição M4, com o horizonte de 14 dias.

Uso: python3 extras/m4.py PASTA [--baixar]
PASTA deve ter Daily-train.csv e Daily-test.csv, do repositório da competição:
  https://github.com/Mcompetitions/M4-methods, pasta Dataset (cerca de 96 MB).
Com --baixar, o programa baixa os dois arquivos para PASTA. Leva cerca de um minuto.
"""

import csv
import sys
import urllib.request
from pathlib import Path

URL = 'https://raw.githubusercontent.com/Mcompetitions/M4-methods/master/Dataset/{}/Daily-{}.csv'
H = 14


def ler(arquivo):
    with open(arquivo, encoding='utf-8', newline='') as f:
        linhas = csv.reader(f)
        next(linhas)
        return {l[0]: [float(v) for v in l[1:] if v != ''] for l in linhas}


def ses(y, alfa):
    """Suavização exponencial simples: o nível no fim da série."""
    nivel = y[0]
    for v in y[1:]:
        nivel = alfa * v + (1 - alfa) * nivel
    return nivel


def ses_escolhido(y):
    """O alfa de 0,1 a 0,9 com o menor erro de um passo no próprio histórico."""
    melhor = None
    for alfa in [k / 10 for k in range(1, 10)]:
        nivel, erro = y[0], 0.0
        for v in y[1:]:
            erro += (v - nivel) ** 2
            nivel = alfa * v + (1 - alfa) * nivel
        if melhor is None or erro < melhor[0]:
            melhor = (erro, nivel)
    return melhor[1]


METODOS = {
    'ingênuo': lambda y: [y[-1]] * H,
    'média dos últimos 7': lambda y: [sum(y[-7:]) / 7] * H,
    'deriva': lambda y: [y[-1] + (h + 1) * (y[-1] - y[0]) / (len(y) - 1) for h in range(H)],
    'suavização simples': lambda y: [ses_escolhido(y)] * H,
}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1])
    if '--baixar' in sys.argv:
        pasta.mkdir(parents=True, exist_ok=True)
        for parte, nome in (('Train', 'train'), ('Test', 'test')):
            urllib.request.urlretrieve(URL.format(parte, nome), pasta / f'Daily-{nome}.csv')
    treino, teste = ler(pasta / 'Daily-train.csv'), ler(pasta / 'Daily-test.csv')
    soma = {m: [0.0, 0.0] for m in METODOS}
    ganha = {m: 0 for m in METODOS}
    for k, y in treino.items():
        real = teste[k]
        escala = sum(abs(a - b) for a, b in zip(y[1:], y[:-1])) / (len(y) - 1)
        mae_ing = None
        for m, f in METODOS.items():
            prev = f(y)
            mae = sum(abs(r - p) for r, p in zip(real, prev)) / H
            smape = 200 * sum(abs(r - p) / (abs(r) + abs(p)) for r, p in zip(real, prev)) / H
            soma[m][0] += mae / escala
            soma[m][1] += smape
            if m == 'ingênuo':
                mae_ing = mae
            elif mae < mae_ing:
                ganha[m] += 1
    n = len(treino)
    print(f'séries | {n} | horizonte {H} dias | tamanho do treino de {min(map(len, treino.values()))} '
          f'a {max(map(len, treino.values()))} dias')
    print('método | MASE médio | sMAPE médio | séries em que erra menos que o ingênuo')
    for m in METODOS:
        g = '–' if m == 'ingênuo' else f'{ganha[m]} ({100 * ganha[m] / n:.0f}%)'
        print(f'{m} | {soma[m][0] / n:.3f} | {soma[m][1] / n:.2f}% | {g}')


if __name__ == '__main__':
    main()
