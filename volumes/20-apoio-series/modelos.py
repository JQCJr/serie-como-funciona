"""Os modelos de previsão do volume e a avaliação semana a semana. Só a
biblioteca padrão.

Cada modelo recebe o histórico, uma lista de (data, vendas) que termina num
domingo, e devolve a previsão dos sete dias seguintes, de segunda a domingo.
"""

import math
from datetime import timedelta

import calendario as cal
import vendas

H = 7


# ---------- as medidas ----------


def mae(e):
    return sum(abs(x) for x in e) / len(e)


def rmse(e):
    return math.sqrt(sum(x * x for x in e) / len(e))


def mape(reais, erros):
    return (
        100
        * sum(abs(e) / r for r, e in zip(reais, erros) if r > 0)
        / sum(1 for r in reais if r > 0)
    )


def escala_sazonal(hist):
    """O erro médio do ingênuo sazonal no histórico: o denominador do MASE."""
    y = [v for _, v in hist]
    return sum(abs(y[t] - y[t - 7]) for t in range(7, len(y))) / (len(y) - 7)


# ---------- os modelos de base ----------


def ingenuo(hist):
    return [hist[-1][1]] * H


def sazonal(hist):
    return [v for _, v in hist[-7:]]


def media4(hist):
    """A média do mesmo dia da semana nas quatro semanas anteriores."""
    return [sum(hist[-7 * k + j][1] for k in range(1, 5)) / 4 for j in range(7)]


# ---------- Holt-Winters ----------


def holt_winters(hist, a, b, g, passos=H, devolve_ajuste=False):
    """Suavização exponencial com nível, tendência e fator multiplicativo do dia da
    semana."""
    y = [max(v, 1) for _, v in hist]
    nivel = sum(y[:28]) / 28
    tend = (sum(y[28:56]) - sum(y[:28])) / 28 / 28
    fat = [sum(y[j + 7 * k] for k in range(4)) / 4 / nivel for j in range(7)]
    ajuste = []
    for t, v in enumerate(y):
        f = fat[t % 7]
        ajuste.append((nivel + tend) * f)
        novo = a * v / f + (1 - a) * (nivel + tend)
        tend = b * (novo - nivel) + (1 - b) * tend
        fat[t % 7] = g * v / novo + (1 - g) * f
        nivel = novo
    n = len(y)
    prev = [(nivel + (h + 1) * tend) * fat[(n + h) % 7] for h in range(passos)]
    return (prev, ajuste) if devolve_ajuste else prev


GRADE = [
    (a, b, g)
    for a in (0.05, 0.1, 0.2, 0.3, 0.5)
    for b in (0.0, 0.01, 0.05)
    for g in (0.05, 0.1, 0.2, 0.3)
]


# ---------- regressão com o calendário ----------


def atributos(d, com_feira=True):
    """Os números que descrevem um dia: tendência, dia da semana, mês, feriados e
    eventos."""
    x = [1.0, (d - vendas.INICIO).days / 365.25]
    x += [1.0 if d.weekday() == k else 0.0 for k in range(1, 7)]
    x += [1.0 if d.month == m else 0.0 for m in range(2, 13)]
    x.append(1.0 if d in cal.feriados(d.year) else 0.0)
    bf = cal.black_friday(d.year)
    x.append(1.0 if d == bf else 0.0)
    x.append(1.0 if bf < d <= bf + timedelta(days=3) else 0.0)
    x.append(1.0 if (com_feira and cal.na_feira(d)) else 0.0)
    return x


NOMES = (
    ['constante', 'anos desde o início']
    + [f'dia: {cal.DIAS[k]}' for k in range(1, 7)]
    + [f'mês: {m}' for m in range(2, 13)]
    + [
        'feriado',
        'Black Friday',
        'fim de semana da Black Friday',
        'semana da feira',
    ]
)


def resolver(A, b):
    """Eliminação de Gauss com pivô parcial, para o sistema A x = b."""
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0 for i in range(n)]


def ajustar(hist, com_feira=True, ridge=1e-3):
    """Mínimos quadrados no logaritmo das vendas: cada coeficiente vira um fator
    multiplicativo."""
    X = [atributos(d, com_feira) for d, _ in hist]
    y = [math.log(v + 1) for _, v in hist]
    k = len(X[0])
    A = [
        [
            sum(x[i] * x[j] for x in X) + (ridge if i == j and i > 0 else 0)
            for j in range(k)
        ]
        for i in range(k)
    ]
    b = [sum(x[i] * v for x, v in zip(X, y)) for i in range(k)]
    return resolver(A, b)


def regressao(hist, com_feira=True, janela=None):
    h = hist[-janela:] if janela else hist
    w = ajustar(h, com_feira)
    d0 = hist[-1][0]
    return [
        math.exp(
            sum(
                a * b
                for a, b in zip(w, atributos(d0 + timedelta(days=k + 1), com_feira))
            )
        )
        - 1
        for k in range(H)
    ]


# ---------- avaliação semana a semana ----------


def semanas(dias, inicio, fim=None):
    """As segundas-feiras de inicio a fim em que há uma semana inteira de dados."""
    datas = [d for d, _ in dias]
    ultimo = fim or datas[-1]
    return [
        d
        for d in datas
        if d >= inicio and d.weekday() == 0 and d + timedelta(days=6) <= ultimo
    ]


def avaliar(modelo, dias, inicio, fim=None):
    """Toda segunda-feira, prevê a semana com os dados até o domingo; devolve reais,
    previstos e datas."""
    pos = {d: i for i, (d, _) in enumerate(dias)}
    reais, prev, datas = [], [], []
    for seg in semanas(dias, inicio, fim):
        i = pos[seg]
        p = modelo(dias[:i])
        reais += [v for _, v in dias[i : i + H]]
        prev += p
        datas += [d for d, _ in dias[i : i + H]]
    return reais, prev, datas


def resumo(nome, reais, prev, escala):
    e = [p - r for r, p in zip(reais, prev)]
    return (
        f'{nome:24s} | {mae(e):5.1f} | {rmse(e):5.1f} | {mape(reais, e):5.1f}% | '
        f'{mae(e) / escala:4.2f} | '
        f'{sum(e) / len(e):+6.1f}'
    )


CABECALHO = 'modelo                   |   MAE |  RMSE |   MAPE | MASE |   viés'
