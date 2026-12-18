def validar_centavos(texto):
    try:
        valor = int(texto)
    except ValueError:
        raise ValueError(f"Valor inválido: {texto!r}") from None
    if valor <= 0:
        raise ValueError(f"Valor inválido: {texto!r}")
    return valor

for resposta in ["650", " 7 ", "seis"]:
    try:
        print(validar_centavos(resposta))
    except ValueError as erro:
        print("Recusado:", erro)
