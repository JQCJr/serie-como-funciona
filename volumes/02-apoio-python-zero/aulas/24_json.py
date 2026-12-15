import json

gastos = [{"descricao": "Café", "centavos": 650}]
texto = json.dumps(gastos, ensure_ascii=False)
print(texto)
recuperados = json.loads(texto)
print(recuperados[0]["centavos"] + 50)
