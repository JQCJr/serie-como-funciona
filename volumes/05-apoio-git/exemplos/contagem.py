"""Conta as atividades de cada pavilhão da feira."""

from pathlib import Path

total = {}
with Path("agenda.txt").open(encoding="utf-8") as arquivo:
    for linha in arquivo:
        horario, local, atividade = linha.split()
        total[local] = total.get(local, 0) + 1

for local in sorted(total):
    print(local, total[local])
