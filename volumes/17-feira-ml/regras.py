"""Compare quatro regras de previsão nas mesmas partições e veja o erro por data."""

import argparse
from pathlib import Path
from statistics import mean, median
from avaliar import dados, estimar
from preparar import ALVO, RAIZ


def por_sabado(treino, resumo):
    return {
        s: resumo([int(r[ALVO]) for r in treino if int(r['sabado']) == s])
        for s in (0, 1)
    }


def previsores(treino):
    medias, medianas = por_sabado(treino, mean), por_sabado(treino, median)
    return {
        'sábado, duas médias': lambda r: medias[int(r['sabado'])],
        'sábado, duas medianas': lambda r: medianas[int(r['sabado'])],
        'média dos 7 dias': lambda r: estimar('media', r),
        'mesmo dia da semana': lambda r: estimar('semana', r),
    }


def mae(prever, linhas):
    return mean(abs(prever(r) - int(r[ALVO])) for r in linhas)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        'modo', choices=('table', 'dates', 'center'), default='table', nargs='?'
    )
    cli.add_argument('--output', dest='saida', type=Path, default=RAIZ / 'saida')
    opt = cli.parse_args()
    try:
        treino, validacao, teste = (
            dados(opt.saida, n) for n in ('treino', 'validacao', 'teste')
        )
    except FileNotFoundError:
        cli.exit(1, 'Execute preparar.py antes de comparar as regras.\n')
    regras = previsores(treino)
    if opt.modo == 'table':
        print('regra | MAE na validação | MAE no teste')
        for nome, prever in regras.items():
            print(
                f'{nome} | {mae(prever, validacao):.4f} | {mae(prever, teste):.4f}'
            )
        return
    if opt.modo == 'center':
        for s in (0, 1):
            y = sorted(int(r[ALVO]) for r in treino if int(r['sabado']) == s)
            print(f'sabado={s} | vendas no treino |', ' '.join(map(str, y)))
            for nome, centro in (('média', mean(y)), ('mediana', median(y))):
                soma = sum(abs(v - centro) for v in y)
                print(
                    f'  {nome} {centro:.4f} | soma dos erros absolutos {soma:.4f}'
                )
        return
    prever = regras['média dos 7 dias']
    print('data | partição | MAE da média dos 7 dias nos três livros')
    por_data = []
    for nome, linhas in (('validacao', validacao), ('teste', teste)):
        for dia in sorted({r['data_alvo'] for r in linhas}):
            erro = mae(prever, [r for r in linhas if r['data_alvo'] == dia])
            por_data.append(erro)
            print(f'{dia} | {nome} | {erro:.4f}')
    print(
        f'menor {min(por_data):.4f} | maior {max(por_data):.4f} | '
        f'média das 12 datas {mean(por_data):.4f}'
    )


if __name__ == '__main__':
    main()
