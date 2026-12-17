"""Mostre o efeito de incluir o próprio dia previsto na média dos sete dias."""

import argparse
import csv
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from avaliar import dados
from preparar import ALVO, RAIZ


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', dest='saida', type=Path, default=RAIZ / 'saida')
    pasta = cli.parse_args().saida
    try:
        with (pasta / 'painel.csv').open(encoding='utf-8', newline='') as f:
            painel = {
                (r['data_alvo'], r['id_livro']): int(r[ALVO])
                for r in csv.DictReader(f)
                if r[ALVO] != ''
            }
        validacao = dados(pasta, 'validacao')
    except FileNotFoundError:
        cli.exit(1, 'Execute preparar.py antes deste experimento.\n')
    honesto, vazado = [], []
    for r in validacao:
        dia, livro, y = (
            date.fromisoformat(r['data_alvo']),
            r['id_livro'],
            int(r[ALVO]),
        )
        janela = [
            painel[(str(dia - timedelta(days=k)), livro)]
            for k in range(0, 7)
            if (str(dia - timedelta(days=k)), livro) in painel
        ]
        honesto.append(abs(float(r['media_7d']) - y))
        vazado.append(abs(mean(janela) - y))
    print('janela da média | inclui o dia previsto? | MAE na validação')
    print(f'D-7 a D-1 | não | {mean(honesto):.4f}')
    print(f'D-6 a D | sim | {mean(vazado):.4f}')


if __name__ == '__main__':
    main()
