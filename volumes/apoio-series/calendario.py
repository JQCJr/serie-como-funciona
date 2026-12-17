"""O calendário da livraria: feriados nacionais, a semana da feira e as datas
do varejo.

Uso: python3 calendario.py 2026     (os dias especiais de um ano)
"""

import sys
from datetime import date, timedelta

DIAS = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
FEIRA = {
    2024: (date(2024, 6, 4), date(2024, 6, 9)),
    2025: (date(2025, 6, 10), date(2025, 6, 15)),
    2026: (date(2026, 6, 8), date(2026, 6, 13)),
}


def pascoa(ano):
    """O domingo de Páscoa, pelo algoritmo anônimo do calendário gregoriano."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = (h + l - 7 * m + 114) % 31 + 1
    return date(ano, mes, dia)


def feriados(ano):
    """Os feriados nacionais e as datas móveis que o comércio trata como feriado."""
    p = pascoa(ano)
    fixos = [
        (1, 1, 'Confraternização'),
        (4, 21, 'Tiradentes'),
        (5, 1, 'Dia do Trabalho'),
        (9, 7, 'Independência'),
        (10, 12, 'Nossa Senhora Aparecida'),
        (11, 2, 'Finados'),
        (11, 15, 'Proclamação da República'),
        (11, 20, 'Consciência Negra'),
        (12, 25, 'Natal'),
    ]
    d = {date(ano, m, dd): n for m, dd, n in fixos}
    d[p - timedelta(days=48)] = 'Carnaval, segunda'
    d[p - timedelta(days=47)] = 'Carnaval, terça'
    d[p - timedelta(days=2)] = 'Sexta-feira Santa'
    d[p + timedelta(days=60)] = 'Corpus Christi'
    return d


def black_friday(ano):
    """A última sexta-feira de novembro."""
    d = date(ano, 11, 30)
    while d.weekday() != 4:
        d -= timedelta(days=1)
    return d


def na_feira(d):
    ini, fim = FEIRA.get(d.year, (None, None))
    return ini is not None and ini <= d <= fim


def main():
    ano = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    print(f'{ano}: Páscoa em {pascoa(ano):%d/%m}')
    for d, n in sorted(feriados(ano).items()):
        print(f'{d:%d/%m} {DIAS[d.weekday()]}  {n}')
    bf = black_friday(ano)
    print(f'{bf:%d/%m} {DIAS[bf.weekday()]}  Black Friday')
    if ano in FEIRA:
        ini, fim = FEIRA[ano]
        print(
            f'{ini:%d/%m} a {fim:%d/%m}  semana da feira, {DIAS[ini.weekday()]} a '
            f'{DIAS[fim.weekday()]}'
        )


if __name__ == '__main__':
    main()
