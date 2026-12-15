import csv
from io import StringIO

with StringIO(newline="") as arquivo:
    campos = ["descricao", "centavos"]
    escritor = csv.DictWriter(arquivo, fieldnames=campos)
    escritor.writeheader()
    escritor.writerow({"descricao": "Café, pequeno", "centavos": 650})
    arquivo.seek(0)
    item = next(csv.DictReader(arquivo))
    print(item["descricao"], int(item["centavos"]))
