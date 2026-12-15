import csv
from pathlib import Path

caminho = Path("precos_aula.csv")
caminho.write_text('descricao,centavos\n"Café, pequeno",650\nPão,350\n',
                   encoding="utf-8")
total = 0
with caminho.open(encoding="utf-8", newline="") as arquivo:
    for linha in csv.DictReader(arquivo):
        print(linha["descricao"], "|", linha["centavos"])
        total += int(linha["centavos"])
print(total)
