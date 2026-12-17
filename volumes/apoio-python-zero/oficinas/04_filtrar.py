valores = [650, 480, 350]
limite = 480
selecionados = []

for valor in valores:
    if valor > limite:
        selecionados.append(valor)

print(selecionados)
print(sum(selecionados))
