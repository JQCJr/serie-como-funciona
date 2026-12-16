"""O acervo e as perguntas da feira, do volume 27, e as medidas de busca daquele volume.

As funções foram copiadas do laboratório do volume 27, sem mudanças.

Copiado do laboratório do volume 28, sem mudanças.
"""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
TIPOS = ("mesmas palavras", "outras palavras", "nome ou código")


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


def ordenar(pontos, ids):
    """Do maior ponto para o menor. Empates ficam na ordem do acervo."""
    return [i for _p, _n, i in sorted(((-p, n, i) for n, (p, i) in enumerate(zip(pontos, ids))))]


def acerto(ordem, relevantes, k):
    """1 se algum trecho relevante está entre os k primeiros."""
    return 1.0 if set(ordem[:k]) & set(relevantes) else 0.0


def rr(ordem, relevantes):
    """Inverso da posição do primeiro relevante."""
    for pos, ident in enumerate(ordem, 1):
        if ident in relevantes:
            return 1 / pos
    return 0.0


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
