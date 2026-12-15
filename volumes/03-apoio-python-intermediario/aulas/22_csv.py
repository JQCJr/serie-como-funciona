import csv
from io import StringIO

texto = 'descricao,centavos\n"Café, pequeno",650\n'
for item in csv.DictReader(StringIO(texto)):
    print(item["descricao"])
    print(repr(item["centavos"]))
