"""Regressão no logaritmo das vendas, com o calendário: dia da semana, mês,
feriados e eventos.

Uso: python3 regressao.py fit      (os fatores aprendidos com o treino inteiro)
     python3 regressao.py eval     (o teste, com o histórico inteiro e com janelas)
     python3 regressao.py worst    (as cinco piores previsões do teste)
"""

import argparse
import math

import calendario as cal
import modelos as M
import vendas as V


def fit():
    tr, _ = V.dividir()
    w = M.ajustar(tr)
    print(
        f'treino: {len(tr)} dias; {len(w)} coeficientes; o fator é e elevado ao '
        'coeficiente'
    )
    print('atributo                        | coeficiente | fator')
    outros = []
    for nome, c in zip(M.NOMES, w):
        if nome.startswith('mês') and nome not in ('mês: 2', 'mês: 6', 'mês: 12'):
            outros.append(math.exp(c))
            continue
        print(f'{nome:31s} | {c:+11.3f} | {math.exp(c):5.2f}')
    print(
        f'os outros oito meses: fatores de {min(outros):.2f} a {max(outros):.2f}; '
        'a base é segunda-feira, em janeiro'
    )


def evaluate():
    dias = V.serie()
    tr, _ = V.dividir(dias)
    esc = M.escala_sazonal(tr)
    print(M.CABECALHO)
    for nome, f in [
        ('regressão, tudo', M.regressao),
        ('regressão, 365 dias', lambda h: M.regressao(h, janela=365)),
        ('regressão, 180 dias', lambda h: M.regressao(h, janela=180)),
    ]:
        r, p, _ = M.avaliar(f, dias, V.TESTE)
        print(M.resumo(nome, r, p, esc))


def worst():
    dias = V.serie()
    r, p, d = M.avaliar(M.regressao, dias, V.TESTE)
    linhas = sorted(zip(d, r, p), key=lambda x: -abs(x[2] - x[1]))[:5]
    print('data        dia  real  previsto  erro | o dia')
    for dd, rr, pp in sorted(linhas):
        nota = cal.feriados(dd.year).get(
            dd, 'Black Friday' if dd == cal.black_friday(dd.year) else ''
        )
        print(
            f'{dd:%d/%m/%Y}  {cal.DIAS[dd.weekday()]}  {rr:4d}  {pp:8.1f}  '
            f'{pp - rr:+6.1f} | {nota}'
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['fit', 'eval', 'worst'])
    {'fit': fit, 'eval': evaluate, 'worst': worst}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
