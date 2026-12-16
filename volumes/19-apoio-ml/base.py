"""Leitura, divisão por cliente, preparo e medidas usados por todos os programas."""

import csv
import random
from math import sqrt
from pathlib import Path
from statistics import mean, pstdev

RAIZ = Path(__file__).resolve().parent
SEMENTE = 2026
ALVO = 'dias_ate_retirada'
ATRASO = 7  # uma retirada com sete dias ou mais conta como atraso
GENEROS = ('Infantil', 'Poesia', 'Técnico')  # Romance é a categoria de referência
NOMES = ['paginas', 'preco', 'site'] + list(GENEROS)


def ler():
    with (RAIZ / 'dados' / 'encomendas.csv').open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def dividir(linhas, semente=SEMENTE):
    """Sorteia os clientes: 60% para treino, 20% para validação, 20% para teste."""
    clientes = sorted({r['id_cliente'] for r in linhas})
    random.Random(semente).shuffle(clientes)
    a, b = len(clientes) * 6 // 10, len(clientes) * 8 // 10
    lado = {c: 'treino' for c in clientes[:a]}
    lado.update({c: 'validacao' for c in clientes[a:b]})
    lado.update({c: 'teste' for c in clientes[b:]})
    partes = {'treino': [], 'validacao': [], 'teste': []}
    for r in linhas:
        partes[lado[r['id_cliente']]].append(r)
    return partes


def bruto(r):
    """As seis entradas de uma encomenda, nas unidades originais."""
    x = [float(r['paginas']), float(r['preco_centavos']), float(r['canal'] == 'site')]
    return x + [float(r['genero'] == g) for g in GENEROS]


def aprender_escala(treino):
    """Média e desvio padrão das duas colunas numéricas, só com o treino."""
    escala = []
    for j in (0, 1):
        valores = [bruto(r)[j] for r in treino]
        escala.append((mean(valores), pstdev(valores)))
    return escala


def padronizar(x, escala):
    z = [(x[j] - m) / d for j, (m, d) in enumerate(escala)]
    return z + x[2:]


def alvo(r, classe=False):
    dias = int(r[ALVO])
    return int(dias >= ATRASO) if classe else dias


def montar(treino, outras, classe=False, escalar=True):
    """Devolve (X, y) do treino e de cada outra lista, com a escala do treino."""
    escala = aprender_escala(treino)
    pronto = []
    for linhas in [treino] + list(outras):
        X = [bruto(r) for r in linhas]
        if escalar:
            X = [padronizar(x, escala) for x in X]
        pronto.append((X, [alvo(r, classe) for r in linhas]))
    return pronto


def carregar(classe=False, escalar=True):
    """As três partições prontas: treino, validação e teste."""
    p = dividir(ler())
    return montar(p['treino'], [p['validacao'], p['teste']], classe, escalar)


def dobras(linhas, k=5, semente=SEMENTE):
    """Cross-validation por cliente: cada cliente fica de fora uma vez."""
    clientes = sorted({r['id_cliente'] for r in linhas})
    random.Random(semente).shuffle(clientes)
    for i in range(k):
        fora = set(clientes[i::k])
        dentro = [r for r in linhas if r['id_cliente'] not in fora]
        yield dentro, [r for r in linhas if r['id_cliente'] in fora]


def mae(previsto, y):
    return mean(abs(p - v) for p, v in zip(previsto, y))


def rmse(previsto, y):
    return sqrt(mean((p - v) ** 2 for p, v in zip(previsto, y)))


if __name__ == '__main__':
    linhas = ler()
    partes = dividir(linhas)
    print('linhas |', len(linhas), '| clientes |', len({r['id_cliente'] for r in linhas}))
    print('partição | linhas | clientes | média de dias | atrasos')
    for nome, parte in partes.items():
        dias = [alvo(r) for r in parte]
        print(
            f'{nome} | {len(parte)} | {len({r["id_cliente"] for r in parte})} | '
            f'{mean(dias):.4f} | {sum(d >= ATRASO for d in dias)}'
        )
    (Xt, yt), (Xv, yv), _ = carregar()
    media = mean(yt)
    print(f'referência | média do treino {media:.4f}')
    print(
        f'referência na validação | MAE {mae([media] * len(yv), yv):.4f} | '
        f'RMSE {rmse([media] * len(yv), yv):.4f}'
    )
