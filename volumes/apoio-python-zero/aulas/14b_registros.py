gastos = [
    {"descricao": "Café", "centavos": 650},
    {"descricao": "Ônibus", "centavos": 480},
    {"descricao": "Pão", "centavos": 350},
]

total = 0
for gasto in gastos:
    total += gasto["centavos"]
    print(gasto["descricao"], gasto["centavos"])
print("Total:", total)

for chave, valor in gastos[0].items():
    print(chave, "->", valor)
print("categoria" in gastos[0])
