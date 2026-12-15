def total_de(gastos):
    total = 0
    for gasto in gastos:
        total += gasto["centavos"]
    return total


def acima_de(gastos, limite):
    escolhidos = []
    for gasto in gastos:
        if gasto["centavos"] > limite:
            escolhidos.append(gasto["descricao"])
    return escolhidos


compras = [
    {"descricao": "Café", "centavos": 650},
    {"descricao": "Ônibus", "centavos": 480},
    {"descricao": "Pão", "centavos": 350},
]
print(total_de(compras))
print(acima_de(compras, 400))
print(total_de([]))
