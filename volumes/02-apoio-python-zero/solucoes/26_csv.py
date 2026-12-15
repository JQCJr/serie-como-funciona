import csv
from pathlib import Path

caminho = Path("saida_aula.csv")
with caminho.open("w", encoding="utf-8", newline="") as arquivo:
    escritor = csv.writer(arquivo)
    escritor.writerow(["descricao", "centavos"])
    escritor.writerow(["Suco, laranja", 700])
    escritor.writerow(["Pão", 350])

print(caminho.read_text(encoding="utf-8").strip())
with caminho.open(encoding="utf-8", newline="") as arquivo:
    print(len(list(csv.DictReader(arquivo))))
