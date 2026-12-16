"""Desafio 2: cria na API as atividades de um arquivo, sem repetir."""

import os
import sys

sys.path.insert(0, ".")
from cliente import Falha, pedir


def main(caminho):
    chave = os.environ.get("FEIRA_CHAVE")
    if not chave:
        raise Falha("Defina a variável FEIRA_CHAVE com a chave de escrita.")
    _, atuais = pedir("GET", "/atividades")
    existentes = {(a["hora"], a["pavilhao"], a["titulo"]) for a in atuais}
    criadas = puladas = 0
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            partes = linha.split(maxsplit=2)
            if len(partes) != 3:
                continue
            hora, pavilhao, titulo = partes[0], partes[1], partes[2].strip()
            if (hora, pavilhao, titulo) in existentes:
                puladas += 1
                continue
            pedir(
                "POST",
                "/atividades",
                {"hora": hora, "pavilhao": pavilhao, "titulo": titulo},
                chave,
            )
            existentes.add((hora, pavilhao, titulo))
            criadas += 1
    print(f"criadas {criadas}, já existiam {puladas}")


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "agenda_extra.txt")
    except Falha as falha:
        print("Erro:", falha, file=sys.stderr)
        raise SystemExit(1)
