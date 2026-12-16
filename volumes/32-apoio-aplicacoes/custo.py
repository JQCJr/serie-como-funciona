"""Custo e tempo: a tabela dos resultados gravados, o tamanho do contexto e o limite
de tokens de saída.

Uso: python3 custo.py table NOME [NOME ...] [--per-day 2000]
python3 custo.py context | truncate
"""

import argparse
import json

from avaliar import acertou, custo_por_mil, percentil
from app import perguntar
from casos import ler
from feira import RAIZ


def tabela(nomes, por_dia):
    print(f'resultado | acerto | por 1.000 | por mês, {por_dia} por dia | '
          'mediana | p95')
    for nome in nomes:
        caminho = RAIZ / 'resultados' / f'{nome}.jsonl'
        linhas = [json.loads(x) for x in caminho.read_text('utf-8').splitlines()]
        modelo = nome.split('-v')[0]
        mil = custo_por_mil(linhas, modelo)
        ok = 100 * sum(r['ok'] for r in linhas) / len(linhas)
        ms = [r['ms'] for r in linhas]
        print(
            f'{nome} | {ok:.0f}% | US$ {mil:.3f} | US$ '
            f'{mil * por_dia * 30 / 1000:.2f}'
            f' | {percentil(ms, 50)} ms | {percentil(ms, 95)} ms'
        )


def rodar(**opcoes):
    linhas = []
    for caso in ler('dev'):
        r = perguntar(caso['pergunta'], 'v4', 'sim-pequeno', **opcoes)
        linhas.append(dict(caso=caso, ok=acertou(caso, r['campos']), **r))
    return linhas


def main():
    ap = argparse.ArgumentParser(description='Custo e tempo')
    ap.add_argument('mode', choices=['table', 'context', 'truncate'])
    ap.add_argument('nomes', nargs='*')
    ap.add_argument('--per-day', type=int, default=2000)
    a = ap.parse_args()
    if a.mode == 'table':
        tabela(a.nomes, a.per_day)
    elif a.mode == 'context':
        print(
            'seções no contexto | regra, acertos | tokens de entrada | '
            'custo por 1.000'
        )
        for k in (1, 3, 6):
            linhas = rodar(k=k)
            regra = [r for r in linhas if r['caso']['categoria'] == 'regra']
            ent = sum(r['entrada'] for r in linhas) / len(linhas)
            mil = custo_por_mil(linhas, 'sim-pequeno')
            print(
                f'{k} | {sum(r["ok"] for r in regra)} de {len(regra)} | {ent:.0f}'
                f' | US$ {mil:.3f}'
            )
    else:
        print('max_tokens | cortadas | legíveis | acertos')
        for limite in (12, 24, 300):
            linhas = rodar(max_tokens=limite)
            cortadas = sum(r['parada'] == 'max_tokens' for r in linhas)
            legiveis = sum(r['problema'] is None for r in linhas)
            print(
                f'{limite} | {cortadas} | {legiveis} de {len(linhas)} | '
                f'{sum(r["ok"] for r in linhas)}'
            )


if __name__ == '__main__':
    main()
