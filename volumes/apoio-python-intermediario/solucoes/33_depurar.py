def centavos(valor):
    reais, _, resto = valor.partition(",")
    return int(reais) * 100 + int(resto.ljust(2, "0"))

def total_centavos(linhas):
    total = 0
    for linha in linhas:
        descricao, valor = linha.split(";")
        total += centavos(valor)
    return total

for valor in ["4,50", "12", "5,2"]:
    print(valor, "->", centavos(valor))
extrato = ["café;4,50", "pão;12", "ônibus;5,20"]
print("total em centavos:", total_centavos(extrato))
