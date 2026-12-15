def primeira(itens, minimo):
    nomes = (nome for nome, valor in itens if valor >= minimo)
    return next(nomes, None)

compras = [("Café", 650), ("Livro", 900), ("Mesa", 5000)]
print(primeira(compras, 800))
print(primeira(compras, 6000))
