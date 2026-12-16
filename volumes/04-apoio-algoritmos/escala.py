"""Parte VIII. Do custo ao modelo: a conta da atenção e a busca por vizinhos
com e sem índice.

Uso:
  python3 escala.py attention
  python3 escala.py knn
"""

import random
import sys

D_CABECA = 64  # números por token em uma cabeça de atenção


def escores(q, k):
    """Uma cabeça de atenção: o produto de cada token com cada token.
    Devolve a tabela n por n e quantas multiplicações fez."""
    mult, tabela = 0, []
    for a in q:
        linha = []
        for b in k:
            linha.append(sum(x * y for x, y in zip(a, b)))
            mult += len(a)
        tabela.append(linha)
    return tabela, mult


def attention():
    r = random.Random(3)
    print('tokens | escores | multiplicações contadas | n² × d')
    for n in (32, 64, 128):
        q = [[r.random() for _ in range(16)] for _ in range(n)]
        tabela, mult = escores(q, q)
        print(f'{n} | {len(tabela) * len(tabela[0])} | {mult} | {n * n * 16}')
    print()
    print(f'tokens | pares | multiplicações, d = {D_CABECA} | '
          'escores em float16')
    for n in (1024, 4096, 16384, 131072):
        pares = n * n
        mb = 2 * pares / 2 ** 20
        print(f'{n} | {pares} | {pares * D_CABECA} | {mb:.0f} MiB')


def vetores(n=4000, d=16, temas=12, semente=5):
    """Vetores parecidos com os do volume de embeddings: cada título tem um
    tema, e o vetor é o centro do tema mais um ruído."""
    r = random.Random(semente)
    centros = [[r.random() for _ in range(d)] for _ in range(temas)]
    saida = []
    for _ in range(n):
        c = centros[int(r.random() * temas)]
        saida.append([x + (r.random() - 0.5) * 0.6 for x in c])
    return saida


class Conta:
    mult = 0


def dist2(a, b):
    Conta.mult += len(a)
    return sum((x - y) ** 2 for x, y in zip(a, b))


def exatos(base, q, k=10):
    return sorted(range(len(base)), key=lambda i: dist2(base[i], q))[:k]


def grupos(base, g=20, voltas=4):
    """k-means: g centros, que andam para a média dos seus vetores."""
    centros = [list(v) for v in base[:g]]
    for _ in range(voltas):
        membros = [[] for _ in range(g)]
        for i, v in enumerate(base):
            membros[min(range(g), key=lambda c: dist2(v, centros[c]))].append(i)
        for c, ms in enumerate(membros):
            if ms:
                centros[c] = [sum(base[i][j] for i in ms) / len(ms)
                              for j in range(len(base[0]))]
    return centros, membros


def com_indice(base, centros, membros, q, sondas, k=10):
    perto = sorted(range(len(centros)), key=lambda c: dist2(q, centros[c]))
    candidatos = [i for c in perto[:sondas] for i in membros[c]]
    return sorted(candidatos, key=lambda i: dist2(base[i], q))[:k]


def knn():
    base = vetores()
    consultas = vetores(n=50, semente=9)
    Conta.mult = 0
    certos = [set(exatos(base, q)) for q in consultas]
    por_consulta = Conta.mult / len(consultas)
    print(f'vetores | {len(base)} | números por vetor | {len(base[0])}')
    print('busca | multiplicações por consulta | recall@10')
    print(f'exata, todos os vetores | {por_consulta:.0f} | 1.000')
    Conta.mult = 0
    centros, membros = grupos(base)
    construir = Conta.mult
    tamanhos = sorted(len(m) for m in membros)
    for sondas in (1, 2, 4):
        Conta.mult, acertos = 0, 0
        for q, certo in zip(consultas, certos):
            acertos += len(set(com_indice(base, centros, membros, q,
                                          sondas)) & certo)
        print(f'20 grupos, olhando {sondas} | '
              f'{Conta.mult / len(consultas):.0f} | '
              f'{acertos / (10 * len(consultas)):.3f}')
    print(f'construir os grupos | {construir} multiplicações, uma vez')
    print(f'vetores por grupo | menor {tamanhos[0]} | maior {tamanhos[-1]}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'attention':
        attention()
    elif cmd == 'knn':
        knn()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
