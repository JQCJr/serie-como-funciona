texto = "6,5"
reais, virgula, fracao = texto.partition(",")
print(reais, repr(virgula), fracao)

duas_casas = fracao.ljust(2, "0")
centavos = int(reais) * 100 + int(duas_casas)
print(duas_casas)
print(centavos)
