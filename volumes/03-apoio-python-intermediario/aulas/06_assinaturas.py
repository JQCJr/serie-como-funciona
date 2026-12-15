def selecionar(valores, *, minimo=0):
    return [v for v in valores if v >= minimo]

print(selecionar([350, 480, 650], minimo=480))
print(selecionar([350, 480, 650]))
