"""Repete a medida do volume com os vetores de um modelo de embeddings treinado em texto real.

Requer: python3 -m pip install sentence-transformers
Na primeira execução, a biblioteca baixa o modelo, de cerca de 470 MB.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("TQDM_DISABLE", "1")          # sem barras de progresso na saída
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_VERBOSITY", "error")      # sem o aviso de download sem conta
from sentence_transformers import SentenceTransformer  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import acerto, ler_acervo, ler_perguntas, media, ordenar, rr  # noqa: E402
from busca import Lexica                                                 # noqa: E402
from medir import TIPOS, fundir                                          # noqa: E402

MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class Real:
    """Busca pelo cosseno entre o vetor da pergunta e o de cada trecho, os dois dados pelo modelo."""

    def __init__(self, trechos, modelo):
        self.modelo = modelo
        self.ids = [t["id"] for t in trechos]
        textos = [t["titulo"] + ". " + t["texto"] for t in trechos]
        self.matriz = modelo.encode(textos, normalize_embeddings=True)

    def pontos(self, pergunta):
        q = self.modelo.encode([pergunta], normalize_embeddings=True)[0]
        return [float(x) for x in self.matriz @ q]

    def buscar(self, pergunta):
        return ordenar(self.pontos(pergunta), self.ids)


def linha(nome, buscar, perguntas):
    por_tipo = {t: [] for t in TIPOS}
    for p in perguntas:
        por_tipo[p["tipo"]].append(acerto(buscar(p["texto"]), p["relevantes"], 3))
    todas = [x for v in por_tipo.values() for x in v]
    mrr = media(rr(buscar(p["texto"]), p["relevantes"]) for p in perguntas)
    a1 = media(acerto(buscar(p["texto"]), p["relevantes"], 1) for p in perguntas)
    print(f"{nome} | " + " | ".join(f"{media(por_tipo[t]):.4f}" for t in TIPOS) + f" | {media(todas):.4f} | {a1:.4f} | {mrr:.4f}")


if __name__ == "__main__":
    acervo, perguntas = ler_acervo(), ler_perguntas()
    real = Real(acervo, SentenceTransformer(MODELO))
    lexica = Lexica(acervo, "bm25")
    print("modelo |", MODELO.split("/")[1], "| coordenadas |", len(real.matriz[0]))
    print("método | mesmas palavras | outras palavras | nome ou código | todas | acerto no 1º | MRR")
    linha("BM25", lexica.buscar, perguntas)
    linha("modelo real", real.buscar, perguntas)
    linha("BM25 e modelo real", lambda t: fundir([lexica.buscar(t), real.buscar(t)]), perguntas)
    falhas = [p["id"] for p in perguntas if not acerto(real.buscar(p["texto"]), p["relevantes"], 3)]
    print("modelo real, sem acerto entre os 3 | " + (" ".join(falhas) or "nenhuma"))
    for texto in ("Até quando posso buscar o que encomendei?", "título 014"):
        pts = dict(zip(real.ids, real.pontos(texto)))
        print(texto + " | " + " ".join(f"{i}:{pts[i]:.2f}" for i in real.buscar(texto)[:4]))
