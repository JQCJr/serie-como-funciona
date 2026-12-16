"""A série no tempo: um ano de vendas diárias da feira, com semana, tendência e dezembro.

Uso: python3 serie.py summary | weekly | monthly | autocorr | smooth | lags
Copiado do laboratório do volume {v:dados}, sem mudanças.
A série é fabricada aqui mesmo, com semente fixa: 364 dias, de 2 de junho de 2025
a 31 de maio de 2026. A feira abre todos os dias.
"""

import argparse
import datetime
import random

INICIO = datetime.date(2025, 6, 2)                  # uma segunda-feira
DIAS = 364                                          # 52 semanas inteiras
SEMANA = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
PESO_DIA = [0.70, 0.75, 0.80, 0.85, 1.05, 1.55, 1.30]           # a semana da feira
PESO_MES = {1: 0.85, 2: 0.90, 7: 1.10, 12: 1.45}                 # férias, janeiro e Natal
SEMANA_ESPECIAL = (datetime.date(2025, 10, 13), datetime.date(2025, 10, 19))


def gerar(semente=7):
    """Lista de (data, exemplares). Nível × semana × mês × evento, mais um ruído."""
    sorteio, serie = random.Random(semente), []
    for d in range(DIAS):
        data = INICIO + datetime.timedelta(days=d)
        nivel = 40 + 10 * d / (DIAS - 1)                         # cresce de 40 para 50
        valor = nivel * PESO_DIA[data.weekday()] * PESO_MES.get(data.month, 1.0)
        if SEMANA_ESPECIAL[0] <= data <= SEMANA_ESPECIAL[1]:
            valor *= 1.6                                         # semana do autor convidado
        valor *= 1 + sorteio.gauss(0, 0.08)
        serie.append((data, max(0, round(valor))))
    return serie


def media(v):
    return sum(v) / len(v)


def autocorrelacao(v, k):
    """Correlação entre a série e ela mesma k dias antes."""
    m = media(v)
    num = sum((v[i] - m) * (v[i - k] - m) for i in range(k, len(v)))
    return num / sum((x - m) ** 2 for x in v)


def movel(v, janela=7):
    """Média dos últimos `janela` dias, incluindo o próprio dia. None antes de completar."""
    return [None if i + 1 < janela else media(v[i + 1 - janela:i + 1]) for i in range(len(v))]


def resumo(serie):
    v = [x for _, x in serie]
    print(f'{len(v)} dias | de {serie[0][0]} a {serie[-1][0]} | {sum(v)} exemplares')
    print(f'média por dia {media(v):.1f} | menor {min(v)} | maior {max(v)}')
    print('primeiros 10 dias:')
    for data, x in serie[:10]:
        print(f'   {data} {SEMANA[data.weekday()]} | {x}')


def semanal(serie):
    v = [x for _, x in serie]
    m = media(v)
    print('dia | média de exemplares | em relação à média geral')
    for k, nome in enumerate(SEMANA):
        mk = media([x for d, x in serie if d.weekday() == k])
        print(f'{nome} | {mk:.1f} | {mk / m:.2f}')


def mensal(serie):
    print('mês | dias | média por dia')
    meses = []
    for data, x in serie:
        chave = (data.year, data.month)
        if not meses or meses[-1][0] != chave:
            meses.append((chave, []))
        meses[-1][1].append(x)
    for (ano, mes), v in meses:
        print(f'{ano}-{mes:02d} | {len(v)} | {media(v):.1f}')


def autocorr(serie):
    v = [x for _, x in serie]
    print('defasagem, em dias | autocorrelação')
    for k in (1, 2, 3, 6, 7, 8, 14, 28):
        print(f'{k} | {autocorrelacao(v, k):.2f}')


def suavizar(serie):
    v = [x for _, x in serie]
    mm = movel(v)
    print('data | dia | exemplares | média dos 7 dias')
    for i in range(130, 144):
        data = serie[i][0]
        print(f'{data} | {SEMANA[data.weekday()]} | {v[i]} | {mm[i]:.1f}')


def defasagens(serie, i):
    """Features de uma linha de previsão para o dia i: só valores anteriores a i."""
    v = [x for _, x in serie]
    return {'ontem': v[i - 1],
            'há 7 dias': v[i - 7],
            'média dos 7 anteriores': media(v[i - 7:i])}


def lags(serie):
    print('dia previsto | ontem | há 7 dias | média dos 7 anteriores | o dia')
    for i in range(130, 137):
        data = serie[i][0]
        f = defasagens(serie, i)
        print(f"{data} {SEMANA[data.weekday()]} | {f['ontem']} | {f['há 7 dias']} | "
              f"{f['média dos 7 anteriores']:.1f} | {serie[i][1]}")


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('acao', choices=['summary', 'weekly', 'monthly', 'autocorr', 'smooth', 'lags'])
    cli.add_argument('--seed', type=int, default=7)
    opt = cli.parse_args()
    serie = gerar(opt.seed)
    {'summary': resumo, 'weekly': semanal, 'monthly': mensal, 'autocorr': autocorr,
     'smooth': suavizar, 'lags': lags}[opt.acao](serie)


if __name__ == '__main__':
    main()
