"""O BM25 do volume num acervo real: o SciFact, do conjunto de testes BEIR, com 5.183 resumos
científicos e 300 afirmações a verificar, em inglês.

Uso: python3 extras/scifact.py PASTA [--baixar]
PASTA deve ter corpus.parquet, queries.parquet e test.tsv, das páginas BeIR/scifact e
BeIR/scifact-qrels do Hugging Face. Com --baixar, o programa os baixa para PASTA (cerca de 5 MB).
Pede o pacote pyarrow, para ler os arquivos parquet.
"""

import math
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import busca  # noqa: E402

BASE = 'https://huggingface.co/datasets/BeIR/{}/resolve/main/{}'
ARQUIVOS = {'corpus.parquet': ('scifact', 'corpus/corpus-00000-of-00001.parquet'),
            'queries.parquet': ('scifact', 'queries/queries-00000-of-00001.parquet'),
            'test.tsv': ('scifact-qrels', 'test.tsv')}


def ler(pasta):
    import pyarrow.parquet as pq
    corpus = pq.read_table(pasta / 'corpus.parquet').to_pylist()
    consultas = {str(r['_id']): r['text'] for r in pq.read_table(pasta / 'queries.parquet').to_pylist()}
    relevantes = {}
    for linha in (pasta / 'test.tsv').read_text(encoding='utf-8').splitlines()[1:]:
        q, d, nota = linha.split('\t')
        if int(nota) > 0:
            relevantes.setdefault(q, set()).add(d)
    trechos = [dict(id=str(r['_id']), titulo=r['title'], texto=r['text']) for r in corpus]
    return trechos, consultas, relevantes


def ndcg(ordem, certos, k=10):
    ganho = sum(1 / math.log2(i + 2) for i, d in enumerate(ordem[:k]) if d in certos)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(k, len(certos))))
    return ganho / ideal


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pasta = Path(sys.argv[1])
    if '--baixar' in sys.argv:
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, (repo, caminho) in ARQUIVOS.items():
            urllib.request.urlretrieve(BASE.format(repo, caminho), pasta / nome)
    trechos, consultas, relevantes = ler(pasta)
    bm = busca.Lexica(trechos, 'bm25', radicais=False)
    n, soma_ndcg, soma_rec, primeiro = 0, 0.0, 0.0, 0
    for q, certos in sorted(relevantes.items()):
        ordem = bm.buscar(consultas[q])
        n += 1
        soma_ndcg += ndcg(ordem, certos)
        soma_rec += len(certos & set(ordem[:10])) / len(certos)
        primeiro += bool(ordem) and ordem[0] in certos
    print(f'acervo | {len(trechos)} resumos | {n} afirmações de teste com gabarito')
    print(f'BM25 do volume, sem radicais | nDCG em 10 {soma_ndcg / n:.3f} | recall em 10 {soma_rec / n:.3f} | '
          f'certo em primeiro {primeiro} de {n}')


if __name__ == '__main__':
    main()
