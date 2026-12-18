"""O tamanho do trecho: a mesma busca sobre frases, seções, pares de seções e documentos inteiros."""

import re
import sys

from base import ler_acervo, ler_perguntas, media, quebrar
from medir import Hibrida


def unidades(acervo, modo):
    """Recorta o acervo. Cada unidade guarda em 'partes' as seções de onde veio."""
    if modo == "seção":
        return [dict(t, partes=[t["id"]]) for t in acervo]
    if modo == "frase":
        saida = []
        for t in acervo:
            for n, frase in enumerate(re.split(r"(?<=[.?!]) ", t["texto"]), 1):
                ident = f"{t['id']}.{n}"
                saida.append(dict(t, id=ident, texto=frase, titulo="", partes=[t["id"]]))
        return saida
    docs = {}
    for t in acervo:
        docs.setdefault(t["documento"], []).append(t)
    saida = []
    for nome, ts in docs.items():
        if modo == "documento":
            grupos = [ts]
        else:                       # janela de duas seções, avançando uma por vez;
            grupos = [ts[i:i + 2] for i in range(max(1, len(ts) - 1))]  # seção sozinha fica
        for g in grupos:
            saida.append({"id": "+".join(t["id"] for t in g) if len(g) < 3 else nome,
                          "documento": nome, "situacao": g[0]["situacao"],
                          "titulo": " ".join(t["titulo"] for t in g),
                          "texto": " ".join(t["texto"] for t in g),
                          "partes": [t["id"] for t in g]})
    return saida


def modo_comparar():
    acervo, perguntas = ler_acervo(), ler_perguntas()
    print("unidade | quantas | palavras por unidade | acerto no 1º | acerto nos 3 | palavras em 3")
    for modo in ("frase", "seção", "duas seções", "documento"):
        us = unidades(acervo, modo)
        cobertas = {p for u in us for p in u["partes"]}
        assert cobertas == {t["id"] for t in acervo}, f"{modo}: o corte perdeu seções"
        partes = {u["id"]: u["partes"] for u in us}
        tamanho = {u["id"]: len(u["texto"].split()) for u in us}
        busca = Hibrida(us)
        a1, a3, entregue = [], [], []
        for p in perguntas:
            ordem = busca.buscar(p["texto"])
            cobre = lambda ids: any(r in partes[i] for i in ids for r in p["relevantes"])
            a1.append(cobre(ordem[:1])); a3.append(cobre(ordem[:3]))
            entregue.append(sum(tamanho[i] for i in ordem[:3]))
        print(f"{modo} | {len(us)} | {media(tamanho.values()):.1f} | {media(a1):.4f} | {media(a3):.4f} | {media(entregue):.0f}")


def modo_exemplo():
    acervo = ler_acervo()
    for modo in ("frase", "seção", "duas seções"):
        us = [u for u in unidades(acervo, modo) if "REG-4" in u["partes"]]
        print(f"--- {modo}: {len(us)} unidade(s) com a seção REG-4")
        for u in us:
            print(quebrar(f"{u['id']} | {u['texto']}", 88))


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "compare"
    {"compare": modo_comparar, "example": modo_exemplo}[modo]()
