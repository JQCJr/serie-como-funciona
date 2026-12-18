"""Validação em janelas que avançam e intervalos de previsão a partir dos erros
do passado.

Uso: python3 validar.py backtest   (as 52 semanas antes do teste, modelo a modelo)
     python3 validar.py interval   (intervalos de 80% e quantos dias caem dentro)
"""

import argparse
import math
from datetime import date

import modelos as M
import vendas as V

INI = date(2025, 9, 8)  # 52 semanas antes do teste


def modelos_comparados():
    return [
        ('média de 4 semanas', M.media4),
        ('holt-winters', lambda h: M.holt_winters(h, 0.05, 0.01, 0.05)),
        ('regressão, tudo', M.regressao),
        ('regressão, 365 dias', lambda h: M.regressao(h, janela=365)),
        ('regressão, 180 dias', lambda h: M.regressao(h, janela=180)),
    ]


def backtest():
    dias = V.serie()
    print(
        '52 semanas, de 08/09/2025 a 06/09/2026; MAE de cada trimestre de 13 '
        'semanas'
    )
    print('modelo                   |   T1   |   T2   |   T3   |   T4   | as 52')
    for nome, f in modelos_comparados():
        r, p, d = M.avaliar(f, dias, INI, V.TESTE)
        e = [x - y for x, y in zip(p, r)]
        tri = [M.mae(e[91 * k : 91 * (k + 1)]) for k in range(4)]
        print(
            f'{nome:24s} | '
            + ' | '.join(f'{t:6.1f}' for t in tri)
            + f' | {M.mae(e):5.1f}'
        )


def quantil(v, q):
    v = sorted(v)
    pos = q * (len(v) - 1)
    i = int(pos)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (pos - i)


def interval():
    dias = V.serie()
    f = M.regressao  # o modelo que a validação escolheu: a regressão com tudo
    r, p, _ = M.avaliar(f, dias, INI, V.TESTE)
    razoes = [math.log((x + 1) / (y + 1)) for x, y in zip(r, p)]
    lo, hi = quantil(razoes, 0.10), quantil(razoes, 0.90)
    print(
        f'nas 52 semanas antes do teste, o real ficou {1 - math.exp(lo):.0%} ou '
        'mais abaixo do previsto em 10% dos dias,'
    )
    print(f'e {math.exp(hi) - 1:.0%} ou mais acima em outros 10%')
    rt, pt, dt = M.avaliar(f, dias, V.TESTE)
    dentro = sum(
        1
        for x, y in zip(rt, pt)
        if (y + 1) * math.exp(lo) - 1 <= x <= (y + 1) * math.exp(hi) - 1
    )
    print(
        f'intervalo de 80% no teste: {dentro} de {len(rt)} dias dentro, '
        f'{dentro / len(rt):.0%}'
    )
    print('data        real  previsto  intervalo')
    for x, y, d in list(zip(rt, pt, dt))[:7]:
        print(
            f'{d:%d/%m/%Y}  {x:4d}  {y:8.1f}  {(y + 1) * math.exp(lo) - 1:5.0f} a '
            f'{(y + 1) * math.exp(hi) - 1:3.0f}'
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['backtest', 'interval'])
    {'backtest': backtest, 'interval': interval}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
