"""Quanto o canal novo acrescentou às vendas? Cinco maneiras de responder, e a
resposta que o gerador conhece.

Uso: python3 causal.py yoy        (ago. a nov. de 2026 contra os dias de 2025)
     python3 causal.py before     (sete semanas antes contra sete semanas depois)
     python3 causal.py model      (o contrafactual da regressão treinada no antes)
     python3 causal.py placebo    (o mesmo método em datas em que nada aconteceu)
     python3 causal.py control    (a outra loja, que não vende no canal novo)
     python3 causal.py did        (diferenças em diferenças com a outra loja)
     python3 causal.py truth      (o que o gerador fez)
     python3 causal.py seeds      (os dois métodos com outras oito sementes)
"""

import argparse
import math
import random
from datetime import date, timedelta

import calendario as cal
import modelos as M
import vendas as V

ANTES = (
    date(2026, 6, 15),
    date(2026, 8, 2),
)  # sete semanas, depois da semana da feira
DEPOIS = (
    date(2026, 8, 3),
    date(2026, 9, 20),
)  # as sete primeiras semanas do canal novo
JANELA = 56  # o contrafactual olha oito semanas


def entre(dias, a, b):
    return [v for d, v in dias if a <= d <= b]


def controle():
    """A loja do outro bairro: o mesmo calendário, sem a feira e sem o canal novo;
    outra semente."""
    rng = random.Random(21)
    dias, d = [], V.INICIO
    while d <= V.FIM:
        anos = (d - V.INICIO).days / 365.25
        m = 80 * (1 + 0.15 * anos) * V.SEMANA[d.weekday()] * V.epoca(d)
        if d in cal.feriados(d.year):
            m *= 0.55
        bf = cal.black_friday(d.year)
        if d == bf:
            m *= 3.0
        elif bf < d <= bf + timedelta(days=3):
            m *= 1.6
        dias.append((d, max(0, round(m + 1.3 * math.sqrt(m) * V.normal(rng)))))
        d += timedelta(days=1)
    return dias


def efeito(dias, inicio, n=JANELA):
    """Treina a regressão com o que veio antes de inicio e compara n dias reais com
    a previsão."""
    hist = [x for x in dias if x[0] < inicio]
    w = M.ajustar(hist)
    fim = inicio + timedelta(days=n)
    reais = [v for d, v in dias if inicio <= d < fim]
    prev = []
    for k in range(n):
        x = M.atributos(inicio + timedelta(days=k))
        prev.append(math.exp(sum(a * b for a, b in zip(w, x))) - 1)
    return sum(reais) / sum(prev) - 1, reais, prev


def yoy():
    dias = V.serie()
    a = entre(dias, date(2026, 8, 3), date(2026, 11, 29))
    b = entre(dias, date(2025, 8, 3), date(2025, 11, 29))
    print(
        f'03/08 a 29/11 de 2026 | {sum(a)} livros | {sum(a) / len(a):.1f} por dia'
    )
    print(
        f'03/08 a 29/11 de 2025 | {sum(b)} livros | {sum(b) / len(b):.1f} por dia'
    )
    print(f'diferença | {sum(a) / sum(b) - 1:+.1%}')


def before():
    dias = V.serie()
    a, b = entre(dias, *ANTES), entre(dias, *DEPOIS)
    print(
        f'antes, {ANTES[0]:%d/%m} a {ANTES[1]:%d/%m} | {sum(a) / len(a):.1f} por '
        'dia'
    )
    print(
        f'depois, {DEPOIS[0]:%d/%m} a {DEPOIS[1]:%d/%m} | {sum(b) / len(b):.1f} '
        'por dia'
    )
    print(f'diferença | {sum(b) / sum(a) - 1:+.1%}')


def model():
    dias = V.serie()
    e, reais, prev = efeito(dias, V.CANAL)
    print('semana      | real | previsto sem o canal | real / previsto')
    for k in range(0, JANELA, 7):
        r, p = sum(reais[k : k + 7]), sum(prev[k : k + 7])
        print(
            f'{V.CANAL + timedelta(days=k):%d/%m/%Y}  | {r:4d} | {p:20.0f} | '
            f'{r / p:.3f}'
        )
    print(f'oito semanas | {sum(reais)} | {sum(prev):.0f} | efeito {e:+.1%}')


def placebo():
    dias = V.serie()
    inicios, d = [], date(2025, 3, 3)
    while d + timedelta(days=JANELA) <= V.CANAL:
        inicios.append(d)
        d += timedelta(days=7)
    efs = sorted(efeito(dias, d)[0] for d in inicios)
    n = len(efs)
    print(
        f'datas falsas | {n} segundas-feiras, de {inicios[0]:%d/%m/%Y} a '
        f'{inicios[-1]:%d/%m/%Y}'
    )
    print(
        f'efeito falso | menor {efs[0]:+.1%} | mediana {efs[n // 2]:+.1%} | maior '
        f'{efs[-1]:+.1%}'
    )
    print(
        f'90% das datas falsas | de {efs[int(0.05 * n)]:+.1%} a '
        f'{efs[int(0.95 * n)]:+.1%}'
    )
    print(f'data verdadeira | {V.CANAL:%d/%m/%Y} | {efeito(dias, V.CANAL)[0]:+.1%}')


def control():
    liv, out = V.serie(), controle()
    print('semana      | livraria | outra loja | razão')
    seg = date(2026, 5, 4)
    while seg <= date(2026, 9, 14):
        a = sum(entre(liv, seg, seg + timedelta(days=6)))
        b = sum(entre(out, seg, seg + timedelta(days=6)))
        marca = (
            ' <- canal novo'
            if seg == V.CANAL
            else (' <- feira' if cal.na_feira(seg + timedelta(days=4)) else '')
        )
        print(f'{seg:%d/%m/%Y}  | {a:8d} | {b:10d} | {a / b:.3f}{marca}')
        seg += timedelta(days=7)


def did():
    liv, out = V.serie(), controle()
    m = lambda dias, j: sum(entre(dias, *j)) / len(entre(dias, *j))
    la, ld, oa, od = m(liv, ANTES), m(liv, DEPOIS), m(out, ANTES), m(out, DEPOIS)
    print('              | antes | depois | depois / antes')
    print(f'livraria      | {la:5.1f} | {ld:6.1f} | {ld / la:.3f}')
    print(f'outra loja    | {oa:5.1f} | {od:6.1f} | {od / oa:.3f}')
    print(f'diferenças em diferenças | {ld / la / (od / oa) - 1:+.1%}')


def truth():
    print(f'livraria: vendas x 1.20 a partir de {V.CANAL:%d/%m/%Y}, efeito +20.0%')
    print(
        'outra loja: sem o canal; mesma tendência, mesma semana, mesmo calendário'
    )


def com_semente(semente):
    """A série da livraria com outra semente: as mesmas regras, outro ruído."""
    rng = random.Random(semente)
    dias, d = [], V.INICIO
    while d <= V.FIM:
        m = V.esperado(d)
        dias.append((d, max(0, round(m + 1.3 * math.sqrt(m) * V.normal(rng)))))
        d += timedelta(days=1)
    return dias


def seeds():
    out = controle()
    m = lambda dias, j: sum(entre(dias, *j)) / len(entre(dias, *j))
    print('semente | regressão | diferenças em diferenças | distância')
    for s in range(1, 9):
        liv = com_semente(s)
        e = efeito(liv, V.CANAL)[0]
        d = m(liv, DEPOIS) / m(liv, ANTES) / (m(out, DEPOIS) / m(out, ANTES)) - 1
        print(f'{s:7d} | {e:+9.1%} | {d:+24.1%} | {abs(e - d) * 100:.1f} pontos')
    print('a regra do gerador é a mesma nas oito: efeito +20.0%')


def main():
    ops = {
        'yoy': yoy,
        'before': before,
        'model': model,
        'placebo': placebo,
        'control': control,
        'did': did,
        'truth': truth,
        'seeds': seeds,
    }
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=list(ops))
    ops[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
