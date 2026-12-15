import json
import sys
from pathlib import Path

def por_categoria(gastos):
    mapa = {"Café": "Alimentação", "Pão": "Alimentação",
            "Ônibus": "Transporte"}
    totais = {}
    for gasto in gastos:
        grupo = mapa.get(gasto["descricao"], "Outros")
        totais[grupo] = totais.get(grupo, 0) + gasto["centavos"]
    return totais

if __name__ == "__main__":
    caminho = Path(__file__).with_name("compras_exemplo.json")
    if len(sys.argv) == 2:
        caminho = Path(sys.argv[1])
    gastos = json.loads(caminho.read_text(encoding="utf-8"))
    totais = por_categoria(gastos)
    for grupo in sorted(totais):
        print(grupo, totais[grupo])
    print("Total:", sum(totais.values()))
