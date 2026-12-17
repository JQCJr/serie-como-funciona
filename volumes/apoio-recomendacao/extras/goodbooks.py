"""Os vizinhos do volume num acervo real: goodbooks-10k, 53.424 leitores, 10.000 livros
e cerca de 6 milhões de notas do Goodreads, em ordem de tempo.

Uso:
    python3 extras/goodbooks.py checar          confere, nos dados da feira, que as contas
                                                com matrizes dão as listas do vizinhos.py
    python3 extras/goodbooks.py medir PASTA     mede no goodbooks-10k
    python3 extras/goodbooks.py medir PASTA --baixar   baixa antes o ratings.csv (cerca de 70 MB)

Pede o NumPy e o SciPy. As contas são as do vizinhos.py e do popular.py: o cosseno entre
títulos, os 20 vizinhos mais parecidos de cada um, a divisão no tempo e as medidas do
comum.py. Só a forma de fazer a conta muda: com 6 milhões de notas, contar os pares em
dicionários do Python pede memória demais, e as matrizes esparsas fazem a mesma soma.
Os dados estão sob a licença CC BY-SA 4.0, em github.com/zygmuntz/goodbooks-10k.
"""
import csv
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy import sparse

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
URL = 'https://raw.githubusercontent.com/zygmuntz/goodbooks-10k/master/ratings.csv'
K = 10
VIZINHOS = 20


def dividir(sequencias):
    """A regra do comum.py: com 5 interações ou mais, a última vai para o teste e a
    penúltima para a validação; as anteriores formam o treino."""
    treino, validacao, teste = {}, {}, {}
    for u, lista in sequencias.items():
        if len(lista) >= 5:
            validacao[u], teste[u] = lista[-2], lista[-1]
            lista = lista[:-2]
        treino[u] = lista
    return treino, validacao, teste


def matriz(treino, nu, ni):
    linhas = [u for u, lista in treino.items() for _ in lista]
    colunas = [i for lista in treino.values() for i in lista]
    x = sparse.csr_matrix((np.ones(len(linhas), dtype=np.float32), (linhas, colunas)), shape=(nu, ni))
    x.data[:] = 1  # uma interação repetida conta uma vez, como o conjunto do vistos()
    return x


def vizinhos(x, v=VIZINHOS):
    """Cosseno entre colunas e, de cada título, os v mais parecidos; empate fica com o
    menor índice, como a ordem (-semelhança, título) do vizinhos.py."""
    c = (x.T @ x).tocsr().astype(np.float64)
    n = np.asarray(x.sum(axis=0)).ravel()
    c.setdiag(0)
    c.eliminate_zeros()
    c = c.tocoo()
    s = c.data / np.sqrt(n[c.row] * n[c.col])
    ordem = np.lexsort((c.col, -s, c.row))
    r, col, s = c.row[ordem], c.col[ordem], s[ordem]
    inicio = np.searchsorted(r, np.arange(x.shape[1]))
    pos = np.arange(len(r)) - inicio[r]
    manter = pos < v
    return sparse.csr_matrix((s[manter], (r[manter], col[manter])), shape=(x.shape[1], x.shape[1]))


def listas(x, perto, usuarios, k=K, lote=4000):
    """A nota de um título é a soma das semelhanças com o que o leitor já leu; só entram
    títulos com nota acima de zero, como no vizinhos.py."""
    saida = {}
    for a in range(0, len(usuarios), lote):
        us = usuarios[a:a + lote]
        xs = x[us]
        notas = (xs @ perto).toarray()
        notas[xs.nonzero()] = 0
        for j, u in enumerate(us):
            linha = notas[j]
            cand = np.flatnonzero(linha > 0)
            if len(cand) > k:
                corte = np.partition(linha[cand], -k)[-k]
                cand = cand[linha[cand] >= corte]
            ordem = np.lexsort((cand, -linha[cand]))
            saida[u] = cand[ordem][:k].tolist()
    return saida


def medir(listas_por, alvo):
    acertos, ndcg, cobertos = 0, 0.0, set()
    for u, alvo_u in alvo.items():
        lista = listas_por[u]
        cobertos.update(lista)
        if alvo_u in lista:
            acertos += 1
            ndcg += 1 / math.log2(lista.index(alvo_u) + 2)
    return acertos / len(alvo), ndcg / len(alvo), len(cobertos)


def checar():
    import comum
    import vizinhos as vz
    treino_c, validacao, teste = comum.dividir()
    tits = sorted(comum.titulos())
    idx = {t: i for i, t in enumerate(tits)}
    clientes = sorted({c['cliente'] for c in treino_c})
    cidx = {c: i for i, c in enumerate(clientes)}
    tr = {}
    for c in treino_c:
        tr.setdefault(cidx[c['cliente']], []).append(idx[c['titulo']])
    x = matriz(tr, len(clientes), len(tits))
    perto = vizinhos(x)
    alvo = {cidx[c]: idx[t] for c, t in validacao.items()}
    nossas = listas(x, perto, sorted(alvo))
    rec = vz.recomendador(vz.semelhancas(treino_c), VIZINHOS)
    ja = comum.vistos(treino_c)
    iguais = sum(nossas[cidx[c]] == [idx[t] for t in rec(c, ja.get(c, set()), K)] for c in validacao)
    print(f'listas iguais às do vizinhos.py | {iguais} de {len(validacao)}')
    print('medida com matrizes, validação | recall@10 {:.3f} | NDCG@10 {:.3f} | cobertura {}'.format(*medir(nossas, alvo)))


def ler(pasta):
    seq = {}
    with open(pasta / 'ratings.csv', encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            seq.setdefault(int(r['user_id']) - 1, []).append(int(r['book_id']) - 1)
    return seq


def medir_goodbooks(pasta, baixar):
    pasta.mkdir(parents=True, exist_ok=True)
    if baixar and not (pasta / 'ratings.csv').exists():
        urllib.request.urlretrieve(URL, pasta / 'ratings.csv')
    seq = ler(pasta)
    nu, ni = max(seq) + 1, 10000
    total = sum(map(len, seq.values()))
    treino, validacao, teste = dividir(seq)
    print(f'acervo | {len(seq)} leitores | {ni} livros | {total} notas, em ordem de tempo')
    print(f'teste | {len(teste)} leitores, a última nota de cada um')
    x = matriz(treino, nu, ni)
    conta = np.asarray(x.sum(axis=0)).ravel()
    ordem = np.lexsort((np.arange(ni), -conta))
    us = sorted(teste)
    pop = {}
    for u in us:
        ja = set(treino[u])
        pop[u] = [int(i) for i in ordem[:K + len(ja)] if i not in ja][:K]
    sorteio = sum(K / (ni - len(set(treino[u]))) for u in us) / len(us)
    perto = vizinhos(x)
    viz = listas(x, perto, us)
    print('modelo, teste | acertos | recall@10 | NDCG@10 | cobertura do catálogo')
    print(f'sorteio, valor esperado | {sorteio * len(us):.0f} | {sorteio:.3f} | — | —')
    for nome, ls in (('mais lidos', pop), ('vizinhos, 20 por título', viz)):
        r, n, c = medir(ls, teste)
        print(f'{nome} | {round(r * len(us))} | {r:.3f} | {n:.3f} | {c} de {ni}')


def main():
    a = sys.argv[1:]
    if a[:1] == ['checar']:
        checar()
    elif a[:1] == ['medir'] and len(a) >= 2:
        medir_goodbooks(Path(a[1]), '--baixar' in a)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
