gasto = {"descricao": "Café", "centavos": 650}
print(gasto["descricao"])
gasto["centavos"] += 100
print(gasto["centavos"])
print(gasto.get("categoria", "geral"))
