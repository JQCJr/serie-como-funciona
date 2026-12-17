def escolher(compras, opcao):
    if 1 <= opcao <= len(compras):
        return compras[opcao - 1]
    return None

compras = ["Café", "Ônibus", "Pão"]
for opcao in [0, 1, 3, 4]:
    nome = escolher(compras, opcao)
    if nome is None:
        print(opcao, "fora do menu")
    else:
        print(opcao, nome)
