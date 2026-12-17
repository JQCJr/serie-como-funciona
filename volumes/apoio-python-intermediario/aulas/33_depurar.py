def total_centavos(linhas):
    total = 0
    for linha in linhas:
        descricao, valor = linha.split(";")
        breakpoint()
        total += int(valor.replace(",", ""))
    return total

extrato = ["café;4,50", "pão;12", "ônibus;5,20"]
print("total em centavos:", total_centavos(extrato))
