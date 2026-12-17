"""Compare, para o livro 001, o treino original com o do cenário tempo."""

import argparse
from pathlib import Path
from avaliar import dados
from preparar import ALVO, ATRIBUTOS, RAIZ

DIAS = ('2026-06-08', '2026-06-09')


def selecionar(pasta):
    registros = {}
    for linha in dados(pasta, 'treino'):
        dia = linha['data_alvo']
        if linha['id_livro'] == '001' and dia in DIAS:
            if dia in registros:
                raise ValueError(
                    f'{pasta}/treino.csv contém duas linhas de 001 em {dia}.'
                )
            registros[dia] = linha
    for dia in DIAS:
        if dia not in registros:
            raise ValueError(
                f'Falta a linha de 001 em {dia} em {pasta}/treino.csv.'
            )
    return registros


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('--original', type=Path, default=RAIZ / 'referencia')
    cli.add_argument('--changed', dest='alterada', type=Path, default=RAIZ / 'saida-tempo')
    opt = cli.parse_args()
    print(f'Pasta original: {opt.original.resolve()}')
    print(f'Pasta alterada: {opt.alterada.resolve()}')
    try:
        original = selecionar(opt.original)
        alterada = selecionar(opt.alterada)
        print(
            'data | y antes | y depois | média antes | média depois | '
            'atributos alterados'
        )
        for dia in DIAS:
            antes, depois = original[dia], alterada[dia]
            mudaram = [c for c in ATRIBUTOS if float(antes[c]) != float(depois[c])]
            print(
                ' | '.join(
                    [
                        dia,
                        antes[ALVO],
                        depois[ALVO],
                        antes['media_7d'],
                        depois['media_7d'],
                        ', '.join(mudaram) or 'nenhum',
                    ]
                )
            )
    except FileNotFoundError as erro:
        cli.exit(
            1,
            f'Arquivo ausente: {erro.filename}. Confira o comando de preparação.\n',
        )
    except (ValueError, KeyError) as erro:
        cli.exit(1, f'Dados inválidos: {erro}\n')


if __name__ == '__main__':
    main()
