"""As vendas por dia da livraria da feira, de 1º de janeiro de 2024 a 29 de
novembro de 2026.

A série é gerada por regras escritas aqui, com uma semente fixa: tendência, dia
da semana, época do ano, feriados, a semana da feira, a Black Friday, um canal
novo a partir de agosto de 2026 e ruído.
Uso: python3 vendas.py show     (as primeiras semanas e os totais)
     python3 vendas.py week     (a média por dia da semana)
     python3 vendas.py month    (os totais por mês, ano a ano)
     python3 vendas.py events   (os dias especiais e o que venderam)
"""

import argparse
import math
import random
from datetime import date, timedelta

import calendario as cal

INICIO, FIM = date(2024, 1, 1), date(2026, 11, 29)
TESTE = date(
    2026, 9, 7
)  # a primeira segunda-feira de setembro: o teste começa aqui
SEMANA = [0.85, 0.90, 0.95, 1.00, 1.15, 1.35, 0.80]
CANAL = date(
    2026, 8, 3
)  # um marketplace novo começa a vender os livros da livraria


def epoca(d):
    """O efeito da época do ano: volta às aulas, Dia das Crianças, dezembro."""
    if (d.month == 1 and d.day >= 15) or d.month == 2:
        return 1.30
    if d.month == 10 and 5 <= d.day <= 12:
        return 1.20
    if d.month == 12 and d.day <= 23:
        return 1.50
    if d.month == 12 and d.day >= 24:
        return 0.60
    return 1.0


def normal(rng):
    """Uma normal padrão por Box-Muller, só com random(): a mesma em qualquer versão
    do Python."""
    u1, u2 = rng.random(), rng.random()
    return math.sqrt(-2 * math.log(1 - u1)) * math.cos(2 * math.pi * u2)


def esperado(d):
    """As vendas médias de um dia, antes do ruído."""
    anos = (d - INICIO).days / 365.25
    v = 120 * (1 + 0.15 * anos) * SEMANA[d.weekday()] * epoca(d)
    if d in cal.feriados(d.year):
        v *= 0.55
    if cal.na_feira(d):
        v *= 2.5
    bf = cal.black_friday(d.year)
    if d == bf:
        v *= 3.0
    elif bf < d <= bf + timedelta(days=3):
        v *= 1.6
    if d >= CANAL:
        v *= 1.20
    return v


def serie():
    """A lista de (data, vendas), um dia por linha."""
    rng = random.Random(20)
    dias, d = [], INICIO
    while d <= FIM:
        m = esperado(d)
        dias.append((d, max(0, round(m + 1.3 * math.sqrt(m) * normal(rng)))))
        d += timedelta(days=1)
    return dias


def dividir(dias=None):
    """Treino até o domingo antes de TESTE; teste daí até o fim."""
    dias = dias or serie()
    return [x for x in dias if x[0] < TESTE], [x for x in dias if x[0] >= TESTE]


def show():
    dias = serie()
    print(f'{len(dias)} dias, de {dias[0][0]:%d/%m/%Y} a {dias[-1][0]:%d/%m/%Y}')
    print('data        dia  vendas')
    for d, y in dias[:10]:
        print(f'{d:%d/%m/%Y}  {cal.DIAS[d.weekday()]}  {y:6d}')
    for ano in (2024, 2025, 2026):
        v = [y for d, y in dias if d.year == ano]
        total = f'{sum(v):,}'.replace(',', '.')
        print(
            f'{ano}: {len(v)} dias, {total} livros, média {sum(v) / len(v):.1f} '
            'por dia'
        )
    tr, te = dividir(dias)
    print(
        f'treino: {len(tr)} dias, até {tr[-1][0]:%d/%m/%Y}; teste: {len(te)} '
        f'dias, {len(te) // 7} semanas'
    )


def week():
    dias = [x for x in serie() if x[0].year == 2025]
    print('dia | média 2025 | relação com a média da semana')
    medias = [
        sum(y for d, y in dias if d.weekday() == k)
        / sum(1 for d, _ in dias if d.weekday() == k)
        for k in range(7)
    ]
    geral = sum(medias) / 7
    for k in range(7):
        print(f'{cal.DIAS[k]} | {medias[k]:10.1f} | {medias[k] / geral:.2f}')


def month():
    dias = serie()
    print('mês | 2024 | 2025 | 2026')
    for m in range(1, 13):
        linha = []
        for ano in (2024, 2025, 2026):
            v = [y for d, y in dias if d.year == ano and d.month == m]
            linha.append(f'{sum(v):5d}' if v else '    -')
        print(f'{m:3d} | ' + ' | '.join(linha))


def events():
    dias = dict(serie())
    print('data        dia  vendas | o que é')
    for ano in (2024, 2025, 2026):
        ini, fim = cal.FEIRA[ano]
        sem = sum(
            dias[ini + timedelta(days=k)] for k in range((fim - ini).days + 1)
        )
        antes = sum(
            dias[ini - timedelta(days=7 - k)] for k in range((fim - ini).days + 1)
        )
        print(
            f'{ini:%d/%m/%Y}  {cal.DIAS[ini.weekday()]}  {sem:6d} | semana da '
            f'feira; a semana anterior vendeu {antes}'
        )
        bf = cal.black_friday(ano)
        if bf in dias:
            print(
                f'{bf:%d/%m/%Y}  {cal.DIAS[bf.weekday()]}  {dias[bf]:6d} | Black '
                'Friday; a sexta anterior vendeu '
                f'{dias[bf - timedelta(days=7)]}'
            )
    d = cal.pascoa(2026) - timedelta(days=2)
    print(
        f'{d:%d/%m/%Y}  {cal.DIAS[d.weekday()]}  {dias[d]:6d} | Sexta-feira '
        'Santa; a sexta anterior vendeu '
        f'{dias[d - timedelta(days=7)]}'
    )
    a = sum(dias[CANAL - timedelta(days=k)] for k in range(1, 29))
    b = sum(dias[CANAL + timedelta(days=k)] for k in range(28))
    print(
        f'{CANAL:%d/%m/%Y}  {cal.DIAS[CANAL.weekday()]}  {dias[CANAL]:6d} | canal '
        f'novo; 28 dias antes: {a}, 28 dias depois: {b}'
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['show', 'week', 'month', 'events'])
    a = ap.parse_args()
    {'show': show, 'week': week, 'month': month, 'events': events}[a.operacao]()


if __name__ == '__main__':
    main()
