valores = [650, 350, 480]
cursor = iter(valores)
print(next(cursor))
print(list(cursor))
print(next(cursor, "fim"))
print(list(valores))
