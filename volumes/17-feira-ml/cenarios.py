"""Gere uma cópia dos três CSVs para uma experiência do guia."""

import argparse
from pathlib import Path
from preparar import RAIZ, ler, gravar
from explorar import ESQUEMAS


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        'caso', choices=('resend', 'conflict', 'space', 'time', 'outage')
    )
    cli.add_argument(
        '--dest', dest='destino', type=Path, help='nova pasta de entrada para este cenário'
    )
    opt = cli.parse_args()
    nomes = dict(resend='reenvio', conflict='conflito', space='espaco')
    opt.caso = dict(nomes, time='tempo', outage='queda')[opt.caso]
    pasta = opt.destino or RAIZ / 'praticas' / opt.caso
    if pasta.exists():
        cli.exit(
            1,
            'A pasta já existe. Reutilize os CSVs ou escolha outra '
            'com --dest.\n',
        )
    tabelas = {
        nome: ler(RAIZ / 'dados', nome, cols) for nome, cols in ESQUEMAS.items()
    }
    if opt.caso in ('reenvio', 'conflito'):
        copia = dict(tabelas['vendas'][0])
        if opt.caso == 'conflito':
            copia['quantidade'] = '9'
        tabelas['vendas'].append(copia)
    elif opt.caso == 'espaco':
        # O último registro do material original é o reenvio de V0001.
        tabelas['vendas'][-1]['id_evento'] += ' '
    elif opt.caso == 'tempo':
        for venda in tabelas['vendas']:
            if venda['id_evento'] == 'V0018':
                venda['quantidade'] = '7'
    else:
        dia = '2026-06-18'
        for linha in tabelas['calendario']:
            if linha['data'] == dia:
                linha['caixa'] = 'ausente'
        tabelas['vendas'] = [r for r in tabelas['vendas'] if r['data'] != dia]
    pasta.mkdir(parents=True, exist_ok=False)
    for nome, linhas in tabelas.items():
        gravar(pasta / (nome + '.csv'), ESQUEMAS[nome], linhas)
    print(pasta)


if __name__ == '__main__':
    main()
