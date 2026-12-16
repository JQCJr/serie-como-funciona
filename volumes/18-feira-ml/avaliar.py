"""Avalie regras simples em ordem temporal com os arquivos de preparar.py."""

import argparse
import csv
from pathlib import Path
from statistics import mean
from preparar import ALVO, RAIZ


def dados(pasta, nome):
    with (pasta / (nome + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def estimar(regra, linha):
    if regra == 'semana' and int(linha['tem_lag_7d']):
        return float(linha['lag_7d'])
    return float(linha['media_7d'])


def mae(regra, linhas):
    if not linhas:
        raise ValueError('partição sem exemplos avaliáveis')
    return mean(abs(estimar(regra, r) - int(r[ALVO])) for r in linhas)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        'etapa',
        choices=('validation', 'test', 'predict'),
        default='validation',
        nargs='?',
    )
    cli.add_argument('--output', dest='saida', type=Path, default=RAIZ / 'saida')
    opt = cli.parse_args()
    print(f'Pasta lida: {opt.saida.resolve()}')
    try:
        validacao = dados(opt.saida, 'validacao')
        erros = {r: mae(r, validacao) for r in ('media', 'semana')}
        regra = min(erros, key=erros.get)  # Empate favorece a média.
        for nome, erro in erros.items():
            print(f'Validação | {nome} | MAE {erro:.4f}')
        print('Regra escolhida:', regra)
        if opt.etapa == 'test':
            print(
                f'Teste | {regra} | MAE {mae(regra,dados(opt.saida,"teste")):.4f}'
            )
        if opt.etapa == 'predict':
            for r in dados(opt.saida, 'prever'):
                print(
                    f'{r["data_alvo"]} | {r["id_livro"]} | {estimar(regra,r):.4f}'
                )
    except FileNotFoundError:
        cli.exit(1, 'Execute preparar.py antes de avaliar.\n')
    except ValueError as erro:
        cli.exit(1, f'Dados inválidos: {erro}\n')


if __name__ == '__main__':
    main()
