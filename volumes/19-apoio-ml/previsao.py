"""Prever uma série: no dia seguinte e até sete dias à frente, com validação que anda no tempo.

Uso: python3 previsao.py baselines | months | horizon
A série é a do volume {v:dados}, fabricada por serie.py. O teste são as últimas 26 semanas,
de 1 de dezembro de 2025 a 31 de maio de 2026. Cada previsão usa só o que se sabia até a véspera.
"""

import argparse
import datetime
from linear import ajustar_exato, prever
from serie import SEMANA, gerar, media

TESTE = datetime.date(2025, 12, 1)


def features(v, datas, origem, alvo):
    """Entradas para prever o dia `alvo` às 21h do dia `origem`: só valores até a origem."""
    dummies = [1.0 if datas[alvo].weekday() == k else 0.0 for k in range(6)]   # domingo é a base
    hoje = [float(v[origem])] if alvo - 7 != origem else []    # a 7 dias, hoje já é há 7 dias
    return [float(v[alvo - 7]), media(v[origem - 6:origem + 1])] + hoje + dummies


def regressao(v, datas, h, ate):
    """Ajusta a regressão para o horizonte h com todos os alvos até o dia `ate`, inclusive."""
    X, y = [], []
    for alvo in range(14, ate + 1):
        origem = alvo - h
        X.append(features(v, datas, origem, alvo))
        y.append(v[alvo])
    return ajustar_exato(X, y)


def previsoes(serie, h=1):
    """Para cada dia de teste, a previsão de cada método, feita h dias antes."""
    datas, v = [d for d, _ in serie], [x for _, x in serie]
    inicio = datas.index(TESTE)
    linhas, w = [], None
    for alvo in range(inicio, len(v)):
        origem = alvo - h
        if w is None or datas[alvo].weekday() == 0:                # reajusta toda segunda-feira
            w = regressao(v, datas, h, origem)                    # só alvos já conhecidos na origem
        linhas.append({'data': datas[alvo], 'real': v[alvo],
                       'ingênuo': v[origem],
                       'sazonal': v[alvo - 7],
                       'média 7': media(v[origem - 6:origem + 1]),
                       'regressão': prever(w, features(v, datas, origem, alvo))})
    return linhas


METODOS = ['ingênuo', 'sazonal', 'média 7', 'regressão']


def mae(linhas, m):
    return media([abs(l[m] - l['real']) for l in linhas])


def baselines(serie):
    linhas = previsoes(serie, 1)
    print(f"teste: {linhas[0]['data']} a {linhas[-1]['data']} | {len(linhas)} dias | "
          f"média real {media([l['real'] for l in linhas]):.1f} por dia")
    print('método | o que prevê para amanhã | erro absoluto médio')
    nomes = {'ingênuo': 'o valor de hoje', 'sazonal': 'o mesmo dia da semana passada',
             'média 7': 'a média dos últimos 7 dias',
             'regressão': 'reta com há 7 dias, média 7, hoje e o dia da semana'}
    for m in METODOS:
        print(f'{m} | {nomes[m]} | {mae(linhas, m):.2f}')
    print('uma semana de previsões, em fevereiro:')
    print('   data | real | ' + ' | '.join(METODOS))
    for l in linhas[70:77]:
        print(f"   {l['data']} {SEMANA[l['data'].weekday()]} | {l['real']} | "
              + ' | '.join(f'{l[m]:.1f}' for m in METODOS))


def meses(serie):
    linhas = previsoes(serie, 1)
    print('mês | média real | ' + ' | '.join(METODOS))
    grupos = {}
    for l in linhas:
        grupos.setdefault((l['data'].year, l['data'].month), []).append(l)
    for (ano, mes), g in grupos.items():
        print(f"{ano}-{mes:02d} | {media([l['real'] for l in g]):.1f} | "
              + ' | '.join(f'{mae(g, m):.2f}' for m in METODOS))
    dez = grupos[(2025, 12)]
    vies = media([l['regressão'] - l['real'] for l in dez])
    print(f'dezembro: a regressão prevê, em média, {-vies:.1f} exemplares por dia a menos que o real')


def horizonte(serie):
    print('dias à frente | ingênuo | sazonal | média 7 | regressão')
    for h in range(1, 8):
        linhas = previsoes(serie, h)
        print(f'{h} | ' + ' | '.join(f'{mae(linhas, m):.2f}' for m in METODOS))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('acao', choices=['baselines', 'months', 'horizon'])
    opt = cli.parse_args()
    serie = gerar(7)
    {'baselines': baselines, 'months': meses, 'horizon': horizonte}[opt.acao](serie)


if __name__ == '__main__':
    main()
