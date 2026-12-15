import json

texto = '[{"centavos": 650}, {"centavos": "480"}, {"centavos": true}]'
for item in json.loads(texto):
    valor = item["centavos"]
    print(repr(valor), isinstance(valor, int), type(valor) is int)
