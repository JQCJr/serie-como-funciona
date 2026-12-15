"""Use X=sabado para ajustar um pequeno regressor de duas médias."""

import argparse
from pathlib import Path
from statistics import mean
from avaliar import dados
from preparar import RAIZ, ALVO


def ajustar(treino):
    return {
        s: mean(int(r[ALVO]) for r in treino if int(r['sabado']) == s)
        for s in (0, 1)
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument(
        '--output', dest='saida',
        type=Path,
        default=RAIZ / 'saida',
        help='pasta com treino.csv e validacao.csv',
    )
    pasta = cli.parse_args().saida.resolve()
    print(f'Pasta lida: {pasta}')
    try:
        treino = dados(pasta, 'treino')
        validacao = dados(pasta, 'validacao')
    except FileNotFoundError as erro:
        cli.exit(
            1,
            f'Arquivo ausente: {erro.filename}. '
            'Confira a pasta e execute preparar.py.\n',
        )
    if not validacao or {linha['sabado'] for linha in treino} != {'0', '1'}:
        cli.exit(
            1, 'O ajuste exige os dois grupos no treino e exemplos na validação.\n'
        )
    modelo = ajustar(treino)
    for s, v in modelo.items():
        print(f'sabado={s} | previsão ajustada {v:.4f}')
    erro = mean(abs(modelo[int(r['sabado'])] - int(r[ALVO])) for r in validacao)
    print(f'Validação | MAE {erro:.4f}')


if __name__ == '__main__':
    main()
