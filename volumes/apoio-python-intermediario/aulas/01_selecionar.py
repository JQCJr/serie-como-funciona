compras = [("Café", 650), ("Pão", 350), ("Ônibus", 480)]
nomes = [nome for nome, valor in compras if valor >= 480]
print(nomes)
