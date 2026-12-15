def preco(texto, linha):
    try:
        valor = int(texto)
    except ValueError as erro:
        raise ValueError(f"Linha {linha}: inteiro inválido") from erro
    if valor <= 0:
        raise ValueError(f"Linha {linha}: use valor positivo")
    return valor

for n, texto in enumerate(["650", "seis", "0"], 2):
    try:
        print(preco(texto, n))
    except ValueError as erro:
        print(erro)
