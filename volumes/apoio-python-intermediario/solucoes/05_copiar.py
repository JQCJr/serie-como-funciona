def simular(compras):
    resultado = []
    for compra in compras:
        item = compra.copy()
        if item["descricao"] == "Café":
            item["centavos"] = max(0, item["centavos"] - 50)
        resultado.append(item)
    return resultado

entrada = [{"descricao": "Café", "centavos": 650}]
print(simular(entrada)[0]["centavos"], entrada[0]["centavos"])
