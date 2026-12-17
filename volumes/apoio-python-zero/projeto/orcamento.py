def resumir(gastos, limite):
    total = 0
    for gasto in gastos:
        total += gasto["centavos"]
    return total, limite - total

if __name__ == "__main__":
    exemplo = [{"descricao": "Café", "centavos": 650},
               {"descricao": "Ônibus", "centavos": 480}]
    total, saldo = resumir(exemplo, 1000)
    print("Gasto:", total)
    print("Saldo:", saldo)
