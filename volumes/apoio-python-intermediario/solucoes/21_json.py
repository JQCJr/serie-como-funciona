def conferir(dados):
    if not isinstance(dados, list):
        raise ValueError("Esperava uma lista")
    for pos, item in enumerate(dados, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Registro {pos}: esperava um objeto")
        if not {"descricao", "centavos"}.issubset(item):
            raise ValueError(f"Registro {pos}: faltou campo")
    return len(dados)

print(conferir([]))
try:
    conferir([{"descricao": "Café"}])
except ValueError as erro:
    print(erro)
