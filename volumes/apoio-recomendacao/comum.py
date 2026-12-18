"""Leitura dos dados, divisão no tempo e as medidas usadas pelos programas."""

import csv
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DADOS = RAIZ / 'dados'
K = 10  # tamanho da lista recomendada


def exigir(caminho, comando):
    if not Path(caminho).exists():
        sys.exit(f'Falta {Path(caminho).relative_to(RAIZ)}. Rode antes: {comando}')


def ler(nome):
    exigir(DADOS / nome, 'python3 gerar.py')
    with open(DADOS / nome, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def titulos():
    return {t['titulo']: t for t in ler('titulos.csv')}


def dividir():
    """Para cada cliente, a última compra vai para o teste e a penúltima para a
    validação; as anteriores formam o treino. Clientes com menos de 5 compras ficam
    só no treino. Assim, o modelo sempre prevê o futuro a partir do passado."""
    compras = sorted(
        ler('compras.csv'),
        key=lambda c: (c['cliente'], int(c['semana']), c['titulo']),
    )
    por_cliente = {}
    for c in compras:
        por_cliente.setdefault(c['cliente'], []).append(c)
    treino, validacao, teste = [], {}, {}
    for cli, lista in por_cliente.items():
        if len(lista) >= 5:
            validacao[cli] = lista[-2]['titulo']
            teste[cli] = lista[-1]['titulo']
            lista = lista[:-2]
        treino += lista
    return treino, validacao, teste


def vistos(treino):
    """Os títulos que cada cliente já comprou no treino."""
    v = {}
    for c in treino:
        v.setdefault(c['cliente'], set()).add(c['titulo'])
    return v


def medir(recomendar, alvo, treino, k=K, excluir=None):
    """Recall@k: em quantos clientes o título comprado depois está na lista. NDCG@k:
    o mesmo, com mais crédito quando ele está no alto da lista. Cobertura: quantos
    títulos diferentes aparecem nas listas. O histórico fica congelado no fim do
    treino; excluir, se dado, tira também uma compra posterior de cada cliente."""
    acertos, ndcg, cobertos = 0, 0.0, set()
    ja = vistos(treino)
    for cli, titulo in alvo.items():
        comprados = ja.get(cli, set()) | ({excluir[cli]} if excluir else set())
        lista = recomendar(cli, comprados, k)
        cobertos.update(lista)
        if titulo in lista:
            acertos += 1
            ndcg += 1 / math.log2(lista.index(titulo) + 2)
    n = len(alvo)
    return acertos / n, ndcg / n, len(cobertos)


def linha(nome, resultado, total):
    recall, ndcg, cobertura = resultado
    print(f'{nome} | {recall:.3f} | {ndcg:.3f} | {cobertura} de {total}')
