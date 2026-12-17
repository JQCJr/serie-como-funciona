"""Holt-Winters: nível, tendência e fator do dia da semana, atualizados a cada
dia.

Uso: python3 suavizar.py steps   (os primeiros dias da atualização, conta por conta)
     python3 suavizar.py grid    (as cinco melhores combinações na validação)
     python3 suavizar.py eval    (a melhor combinação no teste, contra as bases)
"""

import argparse
from datetime import date

import calendario as cal
import modelos as M
import vendas as V

VAL_INI, VAL_FIM = date(2026, 6, 15), date(2026, 9, 6)  # 12 semanas antes do teste


def steps():
    dias = V.serie()
    y = [max(v, 1) for _, v in dias]
    a, b, g = 0.2, 0.01, 0.1
    nivel = sum(y[:28]) / 28
    tend = (sum(y[28:56]) - sum(y[:28])) / 28 / 28
    fat = [sum(y[j + 7 * k] for k in range(4)) / 4 / nivel for j in range(7)]
    print(
        f'início: nível {nivel:.1f}, tendência {tend:+.2f} por dia; alfa {a}, '
        f'beta {b}, gama {g}'
    )
    print('data        dia  vendas | previsto | nível  tendência  fator do dia')
    for t in range(10):
        d, v = dias[t][0], y[t]
        f = fat[t % 7]
        prev = (nivel + tend) * f
        novo = a * v / f + (1 - a) * (nivel + tend)
        tend = b * (novo - nivel) + (1 - b) * tend
        fat[t % 7] = g * v / novo + (1 - g) * f
        nivel = novo
        print(
            f'{d:%d/%m/%Y}  {cal.DIAS[d.weekday()]}  {v:6d} | {prev:8.1f} | '
            f'{nivel:5.1f}  {tend:+9.2f}  '
            f'{f:.3f} -> {fat[t % 7]:.3f}'
        )


def melhores():
    dias = V.serie()
    res = []
    for a, b, g in M.GRADE:
        r, p, _ = M.avaliar(
            lambda h, a=a, b=b, g=g: M.holt_winters(h, a, b, g),
            dias,
            VAL_INI,
            VAL_FIM,
        )
        res.append((M.mae([x - y for x, y in zip(p, r)]), a, b, g))
    return sorted(res)


def grid():
    res = melhores()
    print(
        f'{len(M.GRADE)} combinações; validação: 12 semanas, de 15/06/2026 a '
        '06/09/2026'
    )
    print('alfa  beta  gama | MAE na validação')
    for e, a, b, g in res[:5]:
        print(f'{a:4.2f}  {b:4.2f}  {g:4.2f} | {e:5.1f}')
    e, a, b, g = res[-1]
    print(f'a pior: {a:4.2f}  {b:4.2f}  {g:4.2f} | {e:5.1f}')


def evaluate():
    dias = V.serie()
    tr, _ = V.dividir(dias)
    esc = M.escala_sazonal(tr)
    _, a, b, g = melhores()[0]
    print(f'holt-winters com alfa {a}, beta {b}, gama {g}, escolhidos na validação')
    print(M.CABECALHO)
    for nome, f in [
        ('média de 4 semanas', M.media4),
        ('holt-winters', lambda h: M.holt_winters(h, a, b, g)),
    ]:
        r, p, _ = M.avaliar(f, dias, V.TESTE)
        print(M.resumo(nome, r, p, esc))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['steps', 'grid', 'eval'])
    {'steps': steps, 'grid': grid, 'eval': evaluate}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
