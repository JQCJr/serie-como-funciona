"""Busca por vetores: cada trecho vira a média ponderada dos vetores de suas palavras."""

import math
import sys
from collections import Counter

import embeddings
from base import cosseno, ler_acervo, ordenar, termos


class Densa:
    def __init__(self, trechos, vetores=None, pesos="idf"):
        self.trechos = trechos
        self.vetores = vetores or embeddings.carregar()
        self.ids = [t["id"] for t in trechos]
        docs = [termos(t["titulo"] + ". " + t["texto"]) for t in trechos]
        df = Counter(p for d in docs for p in set(d))
        n = len(trechos)
        self.idf = (lambda p: math.log((n + 1) / (df[p] + 1)) + 1) if pesos == "idf" else (lambda p: 1.0)
        self.matriz = [self.vetor(d) for d in docs]

    def vetor(self, palavras):
        """Soma dos vetores das palavras conhecidas, cada um vezes seu idf, com comprimento 1."""
        conhecidas = [p for p in palavras if p in self.vetores]
        if not conhecidas:
            return None
        dim = len(next(iter(self.vetores.values())))
        soma = [0.0] * dim
        for p in conhecidas:
            peso = self.idf(p)
            for k, x in enumerate(self.vetores[p]):
                soma[k] += peso * x
        norma = math.sqrt(sum(x * x for x in soma)) or 1.0
        return [x / norma for x in soma]

    def pontos(self, pergunta):
        q = self.vetor(termos(pergunta))
        if q is None:
            return None
        return [sum(a * b for a, b in zip(q, d)) if d else 0.0 for d in self.matriz]

    def buscar(self, pergunta):
        pts = self.pontos(pergunta)
        return [] if pts is None else ordenar(pts, self.ids)


def mostrar(busca, pergunta, n=3):
    palavras = termos(pergunta)
    fora = [p for p in palavras if p not in busca.vetores]
    print(f"pergunta | {pergunta}")
    print("termos | " + " ".join(palavras) + (" | sem vetor: " + " ".join(fora) if fora else ""))
    pts = busca.pontos(pergunta)
    if pts is None:
        print("  nenhuma palavra da pergunta tem vetor")
        return
    por_id = dict(zip(busca.ids, pts))
    for pos, ident in enumerate(busca.buscar(pergunta)[:n], 1):
        t = next(t for t in busca.trechos if t["id"] == ident)
        print(f"  {pos} | {ident} | {por_id[ident]:.4f} | {t['texto'][:68]}")


def modo_buscar():
    busca = Densa(ler_acervo())
    perguntas = sys.argv[2:] or ["Até quando posso buscar o que encomendei?", "Posso levar meu cachorro?", "título 014"]
    for p in perguntas:
        mostrar(busca, p)


def modo_trecho():
    busca = Densa(ler_acervo())
    i = busca.ids.index("REG-3")
    palavras = termos(busca.trechos[i]["titulo"] + ". " + busca.trechos[i]["texto"])
    print("REG-3 | " + " ".join(palavras))
    print("com vetor | " + " ".join(p for p in palavras if p in busca.vetores))
    print("weights idf | " + " ".join(f"{p}:{busca.idf(p):.2f}" for p in dict.fromkeys(palavras) if p in busca.vetores))
    print("vetor do trecho | " + " ".join(f"{x:+.2f}" for x in busca.matriz[i][:8]) + " ...")
    q = busca.vetor(termos("Até quando posso buscar o que encomendei?"))
    print("vetor da pergunta | " + " ".join(f"{x:+.2f}" for x in q[:8]) + " ...")
    print("cosseno |", f"{cosseno(q, busca.matriz[i]):.4f}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "search"
    {"search": modo_buscar, "chunk": modo_trecho}[modo]()
