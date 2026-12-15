import json

texto = '[{"descricao": "Café", "centavos": 650}]'
dados = json.loads(texto)
print(type(dados).__name__)
print(type(dados[0]).__name__)
print(dados[0]["centavos"] + 350)
