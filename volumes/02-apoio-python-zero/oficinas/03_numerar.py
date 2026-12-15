compras = ["Café", "Ônibus", "Pão"]
for numero, nome in enumerate(compras, start=1):
    print(f"{numero}. {nome}")

opcao = 2
indice = opcao - 1
print(f"Escolha {opcao}: {compras[indice]}")
