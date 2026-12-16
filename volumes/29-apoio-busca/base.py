"""Leitura do acervo, preparo do texto e medidas, usados por todos os programas."""

import math
import re
import textwrap
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SEMENTE = 2026
VAZIAS = set("""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para com sem
e ou que se ao aos à às é são foi ser está estão tem têm há eu me meu minha meus minhas você vocês seu sua
o que qual quais quando onde como quanto quantos quantas até já não sim mais muito este esta isso isto esse essa
posso pode podem vou vai ir faço faz fazer agora dia""".split())
SUFIXOS = ["amentos", "imentos", "amento", "imento", "mente", "acoes", "icoes", "acao", "icao", "adas", "ados", "idas", "idos",
           "ada", "ado", "ida", "ido", "ando", "endo", "indo", "aram", "eram", "iram", "avel", "ivel",
           "ar", "er", "ir", "ei", "ou", "eu", "iu", "am", "em", "as", "os", "es", "a", "o", "e", "i", "s"]


def sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def radical(palavra):
    """Corta o sufixo mais longo da lista, se sobrarem pelo menos quatro letras."""
    if palavra.isdigit():
        return palavra
    for s in SUFIXOS:
        if palavra.endswith(s) and len(palavra) - len(s) >= 4:
            return palavra[:-len(s)]
    return palavra


def termos(texto, radicais=True):
    """Minúsculas, sem acentos, sem palavras vazias e, se pedido, reduzidas ao radical."""
    palavras = re.findall(r"[a-z0-9]+", sem_acento(texto.lower()))
    vazias = {sem_acento(v) for v in VAZIAS}
    palavras = [p for p in palavras if p not in vazias]
    return [radical(p) for p in palavras] if radicais else palavras


def ler_acervo(revogados=False):
    """Um dicionário por trecho: id, documento, título, texto e situação do documento."""
    trechos = []
    for arquivo in sorted((RAIZ / "acervo").glob("*.txt")):
        doc = situacao = None
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            if linha.startswith("# "):
                _sigla, doc, situacao = [p.strip() for p in linha[2:].split("|")]
            elif linha.startswith("## "):
                ident, titulo = [p.strip() for p in linha[3:].split("|")]
                trechos.append({"id": ident, "documento": doc, "titulo": titulo, "texto": "", "situacao": situacao})
            elif linha.strip():
                trechos[-1]["texto"] = (trechos[-1]["texto"] + " " + linha.strip()).strip()
    return [t for t in trechos if revogados or t["situacao"] == "vigente"]


def ler_perguntas(conjunto=None):
    """Perguntas com gabarito. conjunto: 'ajuste' (números pares), 'teste' (ímpares) ou None para todas."""
    linhas = (RAIZ / "perguntas.tsv").read_text(encoding="utf-8").splitlines()[1:]
    perguntas = []
    for linha in linhas:
        ident, tipo, texto, rel = linha.split("\t")
        par = int(ident[1:]) % 2 == 0
        if conjunto is None or (conjunto == "ajuste") == par:
            perguntas.append({"id": ident, "tipo": tipo, "texto": texto, "relevantes": rel.split(",")})
    return perguntas


def cosseno(u, v):
    nu = math.sqrt(sum(a * a for a in u)); nv = math.sqrt(sum(b * b for b in v))
    return sum(a * b for a, b in zip(u, v)) / (nu * nv) if nu and nv else 0.0


def ordenar(pontos, ids):
    """Do maior ponto para o menor. Empates ficam na ordem do acervo."""
    return [i for _p, _n, i in sorted(((-p, n, i) for n, (p, i) in enumerate(zip(pontos, ids))))]


def revocacao(ordem, relevantes, k):
    return len(set(ordem[:k]) & set(relevantes)) / len(relevantes)


def acerto(ordem, relevantes, k):
    """1 se algum trecho relevante está entre os k primeiros."""
    return 1.0 if set(ordem[:k]) & set(relevantes) else 0.0


def rr(ordem, relevantes):
    """Inverso da posição do primeiro relevante."""
    for pos, ident in enumerate(ordem, 1):
        if ident in relevantes:
            return 1 / pos
    return 0.0


def ndcg(ordem, relevantes, k):
    ganho = sum(1 / math.log2(pos + 1) for pos, ident in enumerate(ordem[:k], 1) if ident in relevantes)
    ideal = sum(1 / math.log2(pos + 1) for pos in range(1, min(k, len(relevantes)) + 1))
    return ganho / ideal


def quebrar(texto, largura=90, recuo="  "):
    """Para imprimir: quebra linhas longas, com recuo nas continuações."""
    return "\n".join(textwrap.fill(l, largura, subsequent_indent=recuo) for l in texto.split("\n"))


def media(valores):
    valores = list(valores)
    return sum(valores) / len(valores)


if __name__ == "__main__":
    acervo = ler_acervo(); todos = ler_acervo(revogados=True)
    print("trechos vigentes |", len(acervo), "| com os revogados |", len(todos))
    por_doc = {}
    for t in todos:
        por_doc.setdefault((t["documento"], t["situacao"]), []).append(t)
    for (doc, sit), ts in por_doc.items():
        print(f"{doc} | {sit} | {len(ts)} trechos | {sum(len(t['texto'].split()) for t in ts)} palavras")
    ps = ler_perguntas()
    for tipo in ("mesmas palavras", "outras palavras", "nome ou código"):
        print(f"perguntas, {tipo} | {sum(p['tipo'] == tipo for p in ps)}")
    print("ajuste |", len(ler_perguntas("ajuste")), "| teste |", len(ler_perguntas("teste")))
    t = acervo[2]
    print(t["id"], "|", t["texto"])
    print("termos |", " ".join(termos(t["texto"], radicais=False)))
    print("radicais |", " ".join(termos(t["texto"])))
