original = [{"descricao": "Café", "centavos": 650}]
copia = original.copy()
print(original is copia)
print(original[0] is copia[0])
copia[0]["centavos"] = 600
print(original[0]["centavos"])
