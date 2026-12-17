placar = {}
for nome in ["Ana", "Bia", "Ana"]:
    placar[nome] = placar.get(nome, 0) + 1
print(placar["Ana"])
