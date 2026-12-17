"""As medidas de erro de uma previsão e os três modelos de base, no período de
teste.

Uso: python3 medir.py example     (uma semana do ingênuo sazonal, conta por conta)
     python3 medir.py baselines   (os três modelos de base nas 12 semanas de teste)
"""

import argparse

import calendario as cal
import modelos as M
import vendas as V


def example():
    dias = V.serie()
    tr, te = V.dividir(dias)
    prev = M.sazonal(tr)
    print('a semana de 07/09/2026, prevista com a semana anterior')
    print('data        dia  real  previsto  erro')
    erros = []
    for (d, r), p in zip(te[:7], prev):
        erros.append(p - r)
        print(f'{d:%d/%m/%Y}  {cal.DIAS[d.weekday()]}  {r:4d}  {p:8d}  {p - r:+4d}')
    reais = [r for _, r in te[:7]]
    print(f'MAE  = média dos erros absolutos = {M.mae(erros):.1f}')
    print(f'RMSE = raiz da média dos quadrados = {M.rmse(erros):.1f}')
    print(f'MAPE = média dos erros relativos = {M.mape(reais, erros):.1f}%')
    print(f'viés = média dos erros com sinal = {sum(erros) / 7:+.1f}')


def baselines():
    dias = V.serie()
    tr, _ = V.dividir(dias)
    esc = M.escala_sazonal(tr)
    print(f'12 semanas de teste, 84 dias; escala do MASE: {esc:.1f}')
    print(M.CABECALHO)
    for nome, f in [
        ('ingênuo', M.ingenuo),
        ('ingênuo sazonal', M.sazonal),
        ('média de 4 semanas', M.media4),
    ]:
        r, p, _ = M.avaliar(f, dias, V.TESTE)
        print(M.resumo(nome, r, p, esc))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['example', 'baselines'])
    {'example': example, 'baselines': baselines}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
