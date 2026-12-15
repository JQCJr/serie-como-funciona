def acima(valores, minimo):
    for valor in valores:
        print("Lido", valor)
        if valor >= minimo:
            yield valor

fluxo = acima([350, 650, 900], 500)
print("Criado")
print("Primeiro", next(fluxo))
