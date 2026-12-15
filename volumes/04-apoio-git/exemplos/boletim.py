"""Mostra as atividades de um pavilhão da feira."""

import sys
from pathlib import Path

pavilhao = "Sul"
if len(sys.argv) > 1:
    pavilhao = sys.argv[1]

with Path("agenda.txt").open(encoding="utf-8") as arquivo:
    for linha in arquivo:
        horario, local, atividade = linha.split()
        if local == pavilhao:
            print(horario, atividade)
