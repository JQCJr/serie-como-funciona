"""Troca os vetores do laboratório pelos de um modelo de embeddings servido localmente pelo Ollama.

Este programa não roda na montagem do PDF, que não tem Ollama. Rodou uma vez, em um Mac.
Requer o Ollama em execução e um modelo de embeddings baixado, por exemplo:
    ollama pull nomic-embed-text
    python3 extras/com_modelo.py nomic-embed-text
"""

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import acerto, cosseno, ler_acervo, ler_perguntas, media, ordenar  # noqa: E402

ENDERECO = "http://localhost:11434/api/embed"


def vetores(modelo, textos):
    pedido = urllib.request.Request(ENDERECO, data=json.dumps({"model": modelo, "input": textos}).encode("utf-8"),
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=120) as resposta:
        return json.loads(resposta.read())["embeddings"]


if __name__ == "__main__":
    modelo = sys.argv[1] if len(sys.argv) > 1 else "nomic-embed-text"
    acervo, perguntas = ler_acervo(), ler_perguntas()
    dos_trechos = vetores(modelo, [t["titulo"] + ". " + t["texto"] for t in acervo])
    das_perguntas = vetores(modelo, [p["texto"] for p in perguntas])
    ids = [t["id"] for t in acervo]
    print("modelo |", modelo, "| coordenadas |", len(dos_trechos[0]))
    por_tipo = {}
    for p, q in zip(perguntas, das_perguntas):
        ordem = ordenar([cosseno(q, d) for d in dos_trechos], ids)
        por_tipo.setdefault(p["tipo"], []).append(acerto(ordem, p["relevantes"], 3))
    for tipo, valores in por_tipo.items():
        print(f"{tipo} | acerto entre os 3 | {media(valores):.4f}")
