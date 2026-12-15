def criterio(compra):
    nome, valor = compra
    return (-valor, nome.casefold())

compras = [("Pão", 350), ("Suco", 650), ("Café", 650)]
for nome, valor in sorted(compras, key=criterio):
    print(nome, valor)
