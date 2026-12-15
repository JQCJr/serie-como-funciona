import json

texto = json.dumps([2, 5, 8])
numeros = json.loads(texto)
print(sum(numeros))
