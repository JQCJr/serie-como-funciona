"""Tendência e sazonalidade: a média móvel e os índices do dia da semana e do mês.

Uso: python3 decompor.py ma        (duas semanas com a média móvel de 7 dias)
     python3 decompor.py weekday   (os índices do dia da semana, estimados em 2025)
     python3 decompor.py month     (os índices do mês, em 2024 e em 2025)
"""

import argparse

import calendario as cal
import vendas as V


def movel(y, k=7):
    """Média móvel centrada de k dias; None nas pontas."""
    m = k // 2
    return [
        sum(y[t - m : t + m + 1]) / k if m <= t < len(y) - m else None
        for t in range(len(y))
    ]


def ma():
    dias = V.serie()
    y = [v for _, v in dias]
    mm = movel(y)
    print('data        dia  vendas  média de 7 dias  razão')
    for i, (d, v) in enumerate(dias):
        if d.year == 2025 and d.month == 3 and 10 <= d.day <= 23:
            print(
                f'{d:%d/%m/%Y}  {cal.DIAS[d.weekday()]}  {v:6d}  {mm[i]:15.1f}  '
                f'{v / mm[i]:5.2f}'
            )


def weekday():
    dias = V.serie()
    y = [v for _, v in dias]
    mm = movel(y)
    soma, n = [0.0] * 7, [0] * 7
    for i, (d, v) in enumerate(dias):
        if (
            d.year == 2025
            and mm[i]
            and d not in cal.feriados(d.year)
            and not cal.na_feira(d)
        ):
            soma[d.weekday()] += v / mm[i]
            n[d.weekday()] += 1
    idx = [s / k for s, k in zip(soma, n)]
    media = sum(idx) / 7
    print('dia | índice estimado | o que o gerador usou')
    for k in range(7):
        print(
            f'{cal.DIAS[k]} | {idx[k] / media:15.2f} | '
            f'{V.SEMANA[k] / (sum(V.SEMANA) / 7):.2f}'
        )
    print(f'dias usados: {sum(n)}, sem feriados nem a semana da feira')


def month():
    dias = V.serie()
    print('mês | 2024 | 2025')
    for m in range(1, 13):
        linha = []
        for ano in (2024, 2025):
            v = [y for d, y in dias if d.year == ano and d.month == m]
            todos = [y for d, y in dias if d.year == ano]
            linha.append(f'{(sum(v) / len(v)) / (sum(todos) / len(todos)):.2f}')
        print(f'{m:3d} | ' + ' | '.join(linha))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['ma', 'weekday', 'month'])
    {'ma': ma, 'weekday': weekday, 'month': month}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
