def validar_centavos(texto):
    valor = int(texto)
    if valor <= 0:
        raise ValueError(f"Valor inválido: {texto!r}")
    return valor

for resposta in ["650", "0", "seis"]:
    try:
        print(validar_centavos(resposta))
    except ValueError as erro:
        print("Recusado:", erro)
