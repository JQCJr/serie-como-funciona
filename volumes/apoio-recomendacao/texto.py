"""Recomendar pelo texto: cada título vira um vetor de palavras, e cada cliente,
a soma dos vetores do que comprou.

Uso: python3 texto.py show     (o vetor de um título e os mais parecidos com ele)
     python3 texto.py eval     (recall@10 na validação e no teste)
     python3 texto.py cold     (os cinco títulos sem compra, pelo texto)
Pede dados/sinopses.csv: rode antes python3 sinopses.py.
"""

import csv
import math
import sys
from collections import Counter

from comum import DADOS, dividir, exigir, linha, medir, titulos, vistos


def ler_sinopses():
    exigir(DADOS / 'sinopses.csv', 'python3 sinopses.py')
    with open(DADOS / 'sinopses.csv', encoding='utf-8', newline='') as f:
        return {r['titulo']: r['sinopse'].split() for r in csv.DictReader(f)}


def vetores(sinopses):
    """TF-IDF: a contagem da palavra no título vezes log(N / títulos que a usam).
    Cada vetor é dividido pelo seu comprimento."""
    n = len(sinopses)
    df = Counter(p for palavras in sinopses.values() for p in set(palavras))
    vet = {}
    for t, palavras in sinopses.items():
        v = {p: c * math.log(n / df[p]) for p, c in Counter(palavras).items()}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vet[t] = {p: x / norma for p, x in v.items()}
    return vet


def cosseno(a, b):
    return sum(x * b.get(p, 0.0) for p, x in a.items())


def perfil(comprados, vet):
    """A soma dos vetores dos títulos comprados."""
    soma = Counter()
    for t in comprados:
        soma.update(vet[t])
    return soma


def recomendador(vet):
    def recomendar(cli, ja, k):
        p = perfil(ja, vet)
        notas = {t: cosseno(p, v) for t, v in vet.items() if t not in ja}
        return sorted(notas, key=lambda t: (-notas[t], t))[:k]
    return recomendar


def show(vet, sinopses, tits):
    t = 'T064'
    print(f'{t} | {tits[t]["nome"]} | {tits[t]["genero"]}')
    print('sinopse |', ' '.join(sinopses[t]))
    for p, x in sorted(vet[t].items(), key=lambda i: -i[1])[:4]:
        print(f'  {x:.3f} | {p}')
    parecidos = sorted((cosseno(vet[t], v), o) for o, v in vet.items() if o != t)
    for s, o in parecidos[::-1][:5]:
        print(f'  {s:.3f} | {o} | {tits[o]["nome"]} | {tits[o]["genero"]}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'eval'
    sinopses, tits = ler_sinopses(), titulos()
    vet = vetores(sinopses)
    if cmd == 'show':
        show(vet, sinopses, tits)
        return
    treino, validacao, teste = dividir()
    rec = recomendador(vet)
    if cmd == 'eval':
        print('modelo | recall@10 | NDCG@10 | cobertura do catálogo')
        linha('texto, validação', medir(rec, validacao, treino), len(tits))
        linha('texto, teste', medir(rec, teste, treino), len(tits))
        return
    comprados = {c['titulo'] for c in treino}
    frios = sorted(t for t in tits if t not in comprados)
    ja = vistos(treino)
    listas = {cli: rec(cli, ja.get(cli, set()), 10) for cli in teste}
    print('título sem compra | gênero | em quantas listas do teste aparece')
    for t in frios:
        n = sum(t in lista for lista in listas.values())
        print(f'{t} | {tits[t]["genero"]} | {n} de {len(listas)}')


if __name__ == '__main__':
    main()
