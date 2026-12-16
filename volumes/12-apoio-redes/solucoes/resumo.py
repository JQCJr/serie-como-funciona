"""Desafio 1: quantas atividades há em cada pavilhão e em cada horário."""

import sys

sys.path.insert(0, ".")
from cliente import Falha, pedir

try:
    _, atividades = pedir("GET", "/atividades")
except Falha as falha:
    print("Erro:", falha, file=sys.stderr)
    raise SystemExit(1)

for campo in ("pavilhao", "hora"):
    contagem = {}
    for a in atividades:
        contagem[a[campo]] = contagem.get(a[campo], 0) + 1
    for valor in sorted(contagem):
        print(f"{campo:<9}{valor:<6}{contagem[valor]}")
print("total", len(atividades))
