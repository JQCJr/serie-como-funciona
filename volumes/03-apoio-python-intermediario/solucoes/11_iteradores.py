def medir(valores):
    quantidade = total = 0
    for valor in valores:
        quantidade += 1
        total += valor
    return quantidade, total

cursor = iter([650, 350, 480])
print(medir(cursor))
print(medir(cursor))
