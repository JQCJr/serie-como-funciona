def acima_de(gastos, limite):
    resultado = []
    for gasto in gastos:
        if gasto["centavos"] > limite:
            resultado.append(gasto)
    return resultado

gastos = [{"descricao": "Café", "centavos": 650},
          {"descricao": "Ônibus", "centavos": 480},
          {"descricao": "Pão", "centavos": 350}]
for gasto in acima_de(gastos, 350):
    print(gasto["descricao"], gasto["centavos"])
