from pathlib import Path
from campos_csv import ler_compras

caminho = Path(__file__).with_name("compras_exemplo.csv")
total = 0
for compra in ler_compras(caminho):
    print(compra["descricao"], compra["centavos"])
    total += compra["centavos"]
print("Total:", total)
