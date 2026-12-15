"""Busca por palavras: texto exato, TF-IDF e BM25."""

import math
import sys
from collections import Counter

from base import ler_acervo, ordenar, sem_acento, termos


class Lexica:
    """Índice de palavras de uma lista de trechos. metodo: 'tfidf' ou 'bm25'."""

    def __init__(self, trechos, metodo="tfidf", radicais=True):
        self.trechos, self.metodo, self.radicais = trechos, metodo, radicais
        self.ids = [t["id"] for t in trechos]
        self.docs = [Counter(termos(t["titulo"] + ". " + t["texto"], radicais)) for t in trechos]
        self.n = len(trechos)
        self.df = Counter(p for d in self.docs for p in d)
        self.tamanho = [sum(d.values()) for d in self.docs]
        self.medio = sum(self.tamanho) / self.n
        self.vetores = [self.pesar(d) for d in self.docs]

    def idf(self, palavra):
        if self.metodo == "bm25":
            return math.log(1 + (self.n - self.df[palavra] + 0.5) / (self.df[palavra] + 0.5))
        return math.log((self.n + 1) / (self.df[palavra] + 1)) + 1

    def pesar(self, contagem):
        """Vetor TF-IDF de comprimento 1, guardado como dicionário palavra -> weight."""
        # uma palavra que não existe no acervo não entra no vetor
        v = {p: n * self.idf(p) for p, n in contagem.items() if p in self.df}
        norma = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {p: x / norma for p, x in v.items()}

    def pontos(self, pergunta, k1=1.5, b=0.75):
        q = Counter(termos(pergunta, self.radicais))
        if self.metodo == "tfidf":
            vq = self.pesar(q)
            return [sum(x * d.get(p, 0.0) for p, x in vq.items()) for d in self.vetores]
        pts = []
        for d, tam in zip(self.docs, self.tamanho):
            s = 0.0
            for p in q:
                if p in d:
                    tamanho = 1 - b + b * tam / self.medio
                    s += self.idf(p) * d[p] * (k1 + 1) / (d[p] + k1 * tamanho)
            pts.append(s)
        return pts

    def buscar(self, pergunta):
        """Identificadores dos trechos com alguma palavra da pergunta, do mais ao menos pontuado."""
        pts = self.pontos(pergunta)
        return [i for i in ordenar(pts, self.ids) if pts[self.ids.index(i)] > 0]


def exata(trechos, pergunta):
    """Trechos que contêm a pergunta inteira, sem diferença de maiúsculas e acentos."""
    alvo = sem_acento(pergunta.lower()).strip(" ?")
    return [t["id"] for t in trechos if alvo in sem_acento(t["texto"].lower())]


def mostrar(busca, pergunta, n=3):
    pts = busca.pontos(pergunta)
    por_id = dict(zip(busca.ids, pts))
    ordem = busca.buscar(pergunta)
    print(f"pergunta | {pergunta}")
    print("termos | " + " ".join(termos(pergunta, busca.radicais)))
    if not ordem:
        print("  nenhum trecho tem alguma dessas palavras")
    for pos, ident in enumerate(ordem[:n], 1):
        t = next(t for t in busca.trechos if t["id"] == ident)
        print(f"  {pos} | {ident} | {por_id[ident]:.4f} | {t['texto'][:68]}")


def modo_exata():
    acervo = ler_acervo()
    for pergunta in ("prazo de retirada", "retirados na banca", "Até quando posso buscar o que encomendei?", "desconto"):
        print(f"{pergunta} | {' '.join(exata(acervo, pergunta)) or 'nenhum trecho'}")


def modo_pesos():
    busca = Lexica(ler_acervo())
    print("trechos |", busca.n, "| palavras distintas |", len(busca.df))
    for palavra in ("feira", "reserva", "retirar", "desconto", "014"):
        r = termos(palavra)[0]
        print(f"{r} | aparece em {busca.df[r]} trechos | idf {busca.idf(r):.4f}")
    i = busca.ids.index("REG-3")
    pesos = sorted(busca.vetores[i].items(), key=lambda kv: -kv[1])
    print("vetor de REG-3 | " + " ".join(f"{p}:{x:.2f}" for p, x in pesos[:4]))
    print("               | " + " ".join(f"{p}:{x:.2f}" for p, x in pesos[4:]))


def modo_buscar():
    acervo = ler_acervo()
    perguntas = sys.argv[2:] or ["Qual é o prazo de retirada dos livros reservados?", "Até quando posso buscar o que encomendei?", "título 014"]
    for metodo in ("tfidf", "bm25"):
        print("---", metodo)
        busca = Lexica(acervo, metodo)
        for p in perguntas:
            mostrar(busca, p)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "search"
    {"exact": modo_exata, "weights": modo_pesos, "search": modo_buscar}[modo]()
