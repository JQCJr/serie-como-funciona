"""Três perguntas da livraria: a semana da feira, o estoque da Black Friday e o
canal novo de agosto.

Uso: python3 feira.py june      (a semana da feira de 2026, prevista na segunda)
     python3 feira.py stock     (quantos livros ter na semana da Black Friday)
     python3 feira.py channel   (o erro semana a semana, depois do canal novo)
"""

import argparse
import math
from datetime import date, timedelta

import modelos as M
import validar
import vendas as V


def june():
    dias = V.serie()
    pos = {d: i for i, (d, _) in enumerate(dias)}
    ini = date(2026, 6, 8)
    hist = dias[: pos[ini]]
    reais = [v for _, v in dias[pos[ini] : pos[ini] + 7]]
    print(f'semana de 08/06/2026, segunda a domingo; vendeu {sum(reais)} livros')
    print('modelo                       | previsto | erro na semana')
    for nome, f in [
        ('média de 4 semanas', M.media4),
        ('holt-winters', lambda h: M.holt_winters(h, 0.05, 0.01, 0.05)),
        (
            'regressão sem a feira',
            lambda h: M.regressao(h, com_feira=False, janela=365),
        ),
        ('regressão com a feira', lambda h: M.regressao(h, janela=365)),
    ]:
        p = f(hist)
        print(f'{nome:28s} | {sum(p):8.0f} | {sum(p) - sum(reais):+6.0f}')


def stock():
    dias = V.serie()
    f = lambda h: M.regressao(h, janela=365)
    r, p, _ = M.avaliar(f, dias, validar.INI, V.TESTE)
    razoes = sorted(
        math.log(sum(r[k : k + 7]) / sum(p[k : k + 7])) for k in range(0, len(r), 7)
    )
    q = validar.quantil(razoes, 0.9)
    pos = {d: i for i, (d, _) in enumerate(dias)}
    ini = date(2026, 11, 23)
    prev = sum(f(dias[: pos[ini]]))
    real = sum(v for _, v in dias[pos[ini] : pos[ini] + 7])
    print('semana de 23/11/2026, com a Black Friday')
    print(f'previsão da regressão: {prev:.0f} livros')
    print(
        'em 52 semanas de validação, o real passou da previsão em mais de '
        f'{math.exp(q) - 1:.0%} em 10% das semanas'
    )
    print(
        f'estoque para atender 90% das semanas: {prev:.1f} x {math.exp(q):.4f} = '
        f'{prev * math.exp(q):.0f} livros'
    )
    print(f'vendas reais da semana: {real}')


def channel():
    dias = V.serie()
    print('semana      | holt-winters | regressão, tudo | regressão, 365 dias')
    modelos = [
        lambda h: M.holt_winters(h, 0.05, 0.01, 0.05),
        M.regressao,
        lambda h: M.regressao(h, janela=365),
    ]
    pos = {d: i for i, (d, _) in enumerate(dias)}
    seg = date(2026, 7, 27)
    while seg <= date(2026, 9, 28):
        i = pos[seg]
        reais = [v for _, v in dias[i : i + 7]]
        vies = [sum(p - r for p, r in zip(m(dias[:i]), reais)) / 7 for m in modelos]
        print(
            f'{seg:%d/%m/%Y}  | {vies[0]:+12.1f} | {vies[1]:+15.1f} | '
            f'{vies[2]:+19.1f}'
        )
        seg += timedelta(days=7)
    print(
        'viés: previsto menos real, média por dia; o canal novo começa em '
        '03/08/2026'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['june', 'stock', 'channel'])
    {'june': june, 'stock': stock, 'channel': channel}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
