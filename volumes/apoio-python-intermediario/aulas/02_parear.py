nomes = ["Café", "Pão"]
valores = [650, 350]
for numero, par in enumerate(zip(nomes, valores, strict=True), 1):
    nome, valor = par
    print(numero, nome, valor)
