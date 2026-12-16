"""Compara dois arquivos de resultados, caso a caso: o que piorou, o que melhorou e
se a mudança pode entrar.

Uso: python3 comparar.py ANTES DEPOIS
Os nomes são os de resultados/, sem o .jsonl.
"""

import json
import math
import sys
from collections import defaultdict

from avaliar import CATEGORIAS
from feira import RAIZ


def ler(nome):
    caminho = RAIZ / 'resultados' / f'{nome}.jsonl'
    if not caminho.exists():
        raise SystemExit(f'Falta {caminho.name}. Rode antes o avaliar.py.')
    por_caso = defaultdict(list)
    cats = {}
    for linha in caminho.read_text(encoding='utf-8').splitlines():
        r = json.loads(linha)
        por_caso[r['id']].append(r['ok'])
        cats[r['id']] = r['categoria']
    return {k: sum(v) / len(v) for k, v in por_caso.items()}, cats


def sinal(pioras, melhoras):
    """Teste do sinal, bilateral: a chance de uma divisão tão desigual entre pioras
    e melhoras se a mudança não fizesse diferença."""
    n = pioras + melhoras
    if n == 0:
        return 1.0
    k = min(pioras, melhoras)
    cauda = sum(math.comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, 2 * cauda)


def main():
    if len(sys.argv) != 3:
        sys.exit('Uso: python3 comparar.py ANTES DEPOIS')
    antes, cats = ler(sys.argv[1])
    depois, _ = ler(sys.argv[2])
    if set(antes) != set(depois):
        sys.exit('Os dois arquivos não têm os mesmos casos.')
    print('categoria | antes | depois | pioraram | melhoraram')
    saldo_cat = {}
    for cat in CATEGORIAS:
        ids = [i for i in antes if cats[i] == cat]
        a = sum(antes[i] for i in ids)
        d = sum(depois[i] for i in ids)
        piorou = sum(depois[i] < antes[i] for i in ids)
        melhorou = sum(depois[i] > antes[i] for i in ids)
        saldo_cat[cat] = d - a
        print(
            f'{cat} | {a:g} de {len(ids)} | {d:g} de {len(ids)} | {piorou} | '
            f'{melhorou}'
        )
    pioras = sorted(i for i in antes if depois[i] < antes[i])
    melhoras = sorted(i for i in antes if depois[i] > antes[i])
    print(
        f'total | {sum(antes.values()):g} | {sum(depois.values()):g} | '
        f'{len(pioras)} | {len(melhoras)}'
    )
    print(
        f'casos que pioraram | {", ".join(pioras[:8]) or "nenhum"}'
        + (' …' if len(pioras) > 8 else '')
    )
    print(f'teste do sinal | p = {sinal(len(pioras), len(melhoras)):.3f}')
    # a regra do portão: nenhuma categoria perde 2 casos ou mais, e o total
    # não perde 3 ou mais
    pior_cat = min(saldo_cat, key=saldo_cat.get)
    bloqueia = saldo_cat[pior_cat] <= -2 or len(pioras) - len(melhoras) >= 3
    motivo = (
        f'{pior_cat} perdeu {-saldo_cat[pior_cat]:g}'
        if saldo_cat[pior_cat] <= -2
        else 'saldo total'
    )
    print('portão | ' + (f'bloqueia: {motivo}' if bloqueia else 'passa'))


if __name__ == '__main__':
    main()
