gastos = [
    {"descricao": "Café", "centavos": 650},
    {"descricao": "Ônibus", "centavos": 480},
]

total = 0
for gasto in gastos:
    print(gasto["descricao"], gasto["centavos"])
    total += gasto["centavos"]

print(f"Total: R$ {total // 100},{total % 100:02d}")
