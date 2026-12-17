from itertools import groupby

compras = [("Alimentação", 650), ("Transporte", 480), ("Alimentação", 350)]
categoria = lambda par: par[0]

for nome, grupo in groupby(sorted(compras, key=categoria), key=categoria):
    print(nome, sum(valor for _, valor in grupo))
print([nome for nome, _ in groupby(compras, key=categoria)])
