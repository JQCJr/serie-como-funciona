"""Os dois melhores modelos do volume com as bibliotecas que os projetos usam:
Holt-Winters no statsmodels e a regressão com o calendário no scikit-learn.
Os mesmos dados, o mesmo teste semana a semana e as mesmas medidas de modelos.py.

Uso: python3 extras/com_statsmodels.py same   (os parâmetros do volume, na biblioteca)
     python3 extras/com_statsmodels.py fit    (a biblioteca escolhe os parâmetros)
Requer: python3 -m pip install statsmodels scikit-learn
"""

import argparse
import math
import sys
import time
import warnings
from datetime import timedelta
from pathlib import Path

from sklearn.linear_model import Ridge
from statsmodels.tsa.holtwinters import ExponentialSmoothing

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import modelos as M  # noqa: E402
import vendas as V  # noqa: E402

A, B, G = 0.05, 0.01, 0.05  # os escolhidos na validação, em suavizar.py grid


def inicio(y):
    """O começo do volume: nível, tendência e fatores das quatro primeiras semanas."""
    nivel = sum(y[:28]) / 28
    tend = (sum(y[28:56]) - sum(y[:28])) / 28 / 28
    fat = [sum(y[j + 7 * k] for k in range(4)) / 4 / nivel for j in range(7)]
    return nivel, tend, fat


def hw_biblioteca(hist, fixos=True):
    """Holt-Winters do statsmodels: tendência somada, fator do dia multiplicado."""
    y = [max(v, 1) for _, v in hist]
    if fixos:
        nivel, tend, fat = inicio(y)
        modelo = ExponentialSmoothing(
            y, trend='add', seasonal='mul', seasonal_periods=7,
            initialization_method='known', initial_level=nivel,
            initial_trend=tend, initial_seasonal=fat,
        )
        ajuste = modelo.fit(smoothing_level=A, smoothing_trend=B,
                            smoothing_seasonal=G, optimized=False)
    else:
        modelo = ExponentialSmoothing(y, trend='add', seasonal='mul',
                                      seasonal_periods=7)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            ajuste = modelo.fit()
        hw_biblioteca.ultimos = ajuste.params
    return list(ajuste.forecast(M.H))


def regressao_biblioteca(hist, janela=365):
    """Ridge do scikit-learn sobre os atributos de modelos.py, sem a coluna constante:
    a biblioteca põe o intercepto por conta própria e não o penaliza, como ajustar."""
    h = hist[-janela:]
    X = [M.atributos(d)[1:] for d, _ in h]
    y = [math.log(v + 1) for _, v in h]
    r = Ridge(alpha=1e-3).fit(X, y)
    d0 = hist[-1][0]
    futuro = [M.atributos(d0 + timedelta(days=k + 1))[1:] for k in range(M.H)]
    return [math.exp(v) - 1 for v in r.predict(futuro)]


def medir(nome, f, dias, esc):
    t = time.perf_counter()
    r, p, _ = M.avaliar(f, dias, V.TESTE)
    seg = time.perf_counter() - t
    return M.resumo(nome, r, p, esc), seg


def same():
    dias = V.serie()
    tr, _ = V.dividir(dias)
    esc = M.escala_sazonal(tr)
    print(f'teste: de {V.TESTE:%d/%m/%Y} ao fim da série, semana a semana')
    print(M.CABECALHO)
    pares = [
        ('holt-winters, volume', lambda h: M.holt_winters(h, A, B, G)),
        ('holt-winters, statsm.', hw_biblioteca),
        ('regressão 365, volume', lambda h: M.regressao(h, janela=365)),
        ('regressão 365, sklearn', regressao_biblioteca),
    ]
    for nome, f in pares:
        print(medir(nome, f, dias, esc)[0])
    h = dias[: [d for d, _ in dias].index(V.TESTE)]
    a = M.holt_winters(h, A, B, G)
    b = hw_biblioteca(h)
    print('primeira semana, holt-winters, volume  :', ' '.join(f'{v:6.1f}' for v in a))
    print('primeira semana, holt-winters, statsm. :', ' '.join(f'{v:6.1f}' for v in b))


def fit():
    dias = V.serie()
    tr, _ = V.dividir(dias)
    esc = M.escala_sazonal(tr)
    print(M.CABECALHO)
    linha, seg = medir('holt-winters, statsm.', lambda h: hw_biblioteca(h, False), dias, esc)
    print(linha)
    p = hw_biblioteca.ultimos
    print(f'parâmetros na última semana: alfa {p["smoothing_level"]:.3f}, '
          f'beta {p["smoothing_trend"]:.3f}, gama {p["smoothing_seasonal"]:.3f}')
    print(f'tempo do teste inteiro: {seg:.1f} s')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['same', 'fit'])
    {'same': same, 'fit': fit}[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
