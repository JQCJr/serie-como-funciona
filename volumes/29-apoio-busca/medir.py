"""Mede e compara os métodos de busca com as 36 perguntas que têm gabarito."""

import re
import sys

import busca as B
import densa as D
from base import acerto, ler_acervo, ler_perguntas, media, ndcg, revocacao, rr, termos

TIPOS = ("mesmas palavras", "outras palavras", "nome ou código")


def fundir(listas, c=60, n=None):
    """Fusão por posição recíproca: cada lista dá 1 / (c + posição) a cada trecho."""
    pontos = {}
    for ordem in listas:
        for pos, ident in enumerate(ordem[:n], 1):
            pontos[ident] = pontos.get(ident, 0.0) + 1 / (c + pos)
    return sorted(pontos, key=lambda i: -pontos[i])


class Hibrida:
    def __init__(self, trechos, lexica=None, densa=None):
        self.lexica = lexica or B.Lexica(trechos, "bm25")
        self.densa = densa or D.Densa(trechos)

    def buscar(self, pergunta):
        return fundir([self.lexica.buscar(pergunta), self.densa.buscar(pergunta)])


class Reordenada:
    """Segunda etapa: reordena os primeiros da busca híbrida com uma conta mais cara, frase por frase."""

    def __init__(self, trechos, quantos=5, alfa=0.3):
        self.hibrida = Hibrida(trechos)
        self.lexica, self.densa = self.hibrida.lexica, self.hibrida.densa
        self.por_id = {t["id"]: t for t in trechos}
        self.quantos, self.alfa = quantos, alfa

    def pontos(self, pergunta):
        """Por candidato: alfa vezes o BM25 relativo, mais (1 - alfa) vezes o melhor cosseno."""
        candidatos = self.hibrida.buscar(pergunta)[:self.quantos]
        if not candidatos:
            return {}
        bm = dict(zip(self.lexica.ids, self.lexica.pontos(pergunta)))
        maior = max(bm.values()) or 1.0
        q = self.densa.vetor(termos(pergunta))
        pontos = {}
        for ident in candidatos:
            t = self.por_id[ident]
            melhor = 0.0
            for frase in re.split(r"(?<=[.?!]) ", t["texto"]):
                v = self.densa.vetor(termos(t["titulo"] + " " + frase))
                if q and v:
                    melhor = max(melhor, sum(x * y for x, y in zip(q, v)))
            pontos[ident] = self.alfa * bm[ident] / maior + (1 - self.alfa) * melhor
        return pontos

    def buscar(self, pergunta):
        pontos = self.pontos(pergunta)
        return sorted(pontos, key=lambda i: -pontos[i])


def avaliar(buscar, perguntas, k=3, medida=acerto):
    """Média da medida em cada tipo de pergunta e em todas."""
    por_tipo = {t: [] for t in TIPOS}
    rrs = []
    for p in perguntas:
        ordem = buscar(p["texto"])
        por_tipo[p["tipo"]].append(medida(ordem, p["relevantes"], k))
        rrs.append(rr(ordem, p["relevantes"]))
    r = {t: media(v) for t, v in por_tipo.items() if v}
    r["todas"] = media(x for v in por_tipo.values() for x in v)
    r["mrr"] = media(rrs)
    return r


def metodos(trechos):
    return [("TF-IDF", B.Lexica(trechos, "tfidf")), ("BM25", B.Lexica(trechos, "bm25")),
            ("vetores", D.Densa(trechos)), ("híbrida", Hibrida(trechos))]


def modo_comparar(conjunto=None):
    perguntas = ler_perguntas(conjunto)
    print(f"{len(perguntas)} perguntas | acerto entre os 3 primeiros, por tipo de pergunta")
    print("método | mesmas palavras | outras palavras | nome ou código | todas | MRR")
    for nome, m in metodos(ler_acervo()):
        r = avaliar(m.buscar, perguntas)
        print(f"{nome} | " + " | ".join(f"{r[t]:.4f}" for t in TIPOS) + f" | {r['todas']:.4f} | {r['mrr']:.4f}")


def modo_k():
    perguntas = ler_perguntas()
    print("recall médio entre os k primeiros, 36 perguntas")
    print("método | k = 1 | k = 3 | k = 5 | k = 10")
    for nome, m in metodos(ler_acervo()):
        ordens = [(m.buscar(p["texto"]), p["relevantes"]) for p in perguntas]
        print(f"{nome} | " + " | ".join(f"{media(revocacao(o, r, k) for o, r in ordens):.4f}" for k in (1, 3, 5, 10)))


def modo_radicais():
    perguntas = ler_perguntas(); acervo = ler_acervo()
    print("BM25 | palavras distintas no acervo | acerto no 1º | acerto entre os 3 | MRR")
    for nome, rad in (("palavras inteiras", False), ("radicais", True)):
        m = B.Lexica(acervo, "bm25", rad)
        r = avaliar(m.buscar, perguntas)
        a1 = media(acerto(m.buscar(p["texto"]), p["relevantes"], 1) for p in perguntas)
        print(f"{nome} | {len(m.df)} | {a1:.4f} | {r['todas']:.4f} | {r['mrr']:.4f}")
    for palavra in ("retirada", "retirados", "retirar", "reserva", "reservados", "livros", "livro"):
        print(f"  {palavra} -> {termos(palavra)[0]}")


def modo_erros():
    perguntas = ler_perguntas()
    for nome, m in metodos(ler_acervo()):
        falhas = [p["id"] for p in perguntas if not acerto(m.buscar(p["texto"]), p["relevantes"], 3)]
        print(f"{nome} | {len(falhas)} sem acerto entre os 3 | " + " ".join(falhas))


def modo_conta():
    p = next(p for p in ler_perguntas() if p["id"] == "C10")
    acervo = ler_acervo()
    print(f"{p['id']} | {p['texto']} | relevantes: {' '.join(p['relevantes'])}")
    for nome, m in (("BM25", B.Lexica(acervo, "bm25")), ("vetores", D.Densa(acervo))):
        ordem = m.buscar(p["texto"])
        print(f"{nome} | cinco primeiros | " + " ".join(ordem[:5]))
        print(f"  recall em 3 {revocacao(ordem, p['relevantes'], 3):.4f} | posição recíproca {rr(ordem, p['relevantes']):.4f} | nDCG em 5 {ndcg(ordem, p['relevantes'], 5):.4f}")


def modo_fusao():
    acervo = ler_acervo()
    lex, den = B.Lexica(acervo, "bm25"), D.Densa(acervo)
    texto = "O que muda no dia 11 de junho?"
    a, b = lex.buscar(texto), den.buscar(texto)
    print(texto)
    print("  BM25    | " + " ".join(a[:5]))
    print("  vetores | " + " ".join(b[:5]))
    print("  trecho | posição no BM25 | posição nos vetores | pontos da fusão")
    for ident in fundir([a, b])[:5]:
        pa = a.index(ident) + 1 if ident in a else None; pb = b.index(ident) + 1
        pontos = (1 / (60 + pa) if pa else 0) + 1 / (60 + pb)
        print(f"  {ident} | {pa or 'fora'} | {pb} | {pontos:.6f}")
    for texto in ("Até quando posso buscar o que encomendei?", "Cálculo sem pressa está disponível?"):
        print(texto)
        print("  BM25    | " + (" ".join(lex.buscar(texto)[:4]) or "nenhum trecho"))
        print("  vetores | " + (" ".join(den.buscar(texto)[:4]) or "nenhuma palavra com vetor"))
        print("  fusão   | " + " ".join(fundir([lex.buscar(texto), den.buscar(texto)])[:4]))


def modo_teste():
    """A constante da fusão é escolhida nas perguntas de ajuste e conferida nas de teste."""
    acervo = ler_acervo()
    lex, den = B.Lexica(acervo, "bm25"), D.Densa(acervo)
    print("constante c | profundidade | MRR no ajuste | MRR no teste")
    melhor = None
    for c in (1, 10, 60):
        for n in (5, 10, None):
            f = lambda texto: fundir([lex.buscar(texto), den.buscar(texto)], c, n)
            a = avaliar(f, ler_perguntas("ajuste"))["mrr"]; t = avaliar(f, ler_perguntas("teste"))["mrr"]
            print(f"{c} | {n or 'todas'} | {a:.4f} | {t:.4f}")
            if melhor is None or a > melhor[0]:
                melhor = (a, c, n, t)
    print(f"escolhida no ajuste | c = {melhor[1]}, profundidade {melhor[2] or 'todas'} | MRR no teste {melhor[3]:.4f}")


def modo_reordenar():
    acervo = ler_acervo()
    print("acerto no 1º resultado | ajuste | teste")
    hib = Hibrida(acervo)
    linha = lambda nome, m: print(f"{nome} | " + " | ".join(f"{media(acerto(m.buscar(p['texto']), p['relevantes'], 1) for p in ler_perguntas(c)):.4f}" for c in ("ajuste", "teste")))
    linha("híbrida, sem reordenar", hib)
    for alfa in (0.0, 0.3, 0.5, 0.7, 1.0):
        linha(f"reordenada, alfa {alfa}", Reordenada(acervo, 5, alfa))
    m = Reordenada(acervo)
    todas = ler_perguntas()
    print(f"alfa 0.3, nas 36 perguntas | acerto no 1º {media(acerto(m.buscar(p['texto']), p['relevantes'], 1) for p in todas):.4f}"
          f" | sem reordenar {media(acerto(hib.buscar(p['texto']), p['relevantes'], 1) for p in todas):.4f}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "compare"
    {"compare": modo_comparar, "k": modo_k, "stems": modo_radicais, "errors": modo_erros,
     "example": modo_conta, "fusion": modo_fusao, "test": modo_teste, "rerank": modo_reordenar}[modo]()
