import json

texto = '{"id": 4, "titulo": "Capas", "lotada": false, "vagas": null}'
dados = json.loads(texto)
print(type(dados).__name__, dados["titulo"], dados["lotada"], dados["vagas"])

nova = {"hora": "16h", "titulo": "Ação e poesia", "lotada": True}
print(json.dumps(nova))
print(json.dumps(nova, ensure_ascii=False))
print(json.dumps(nova, ensure_ascii=False, indent=2))
