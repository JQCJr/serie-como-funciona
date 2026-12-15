def parear(nomes, valores):
    return list(zip(nomes, valores, strict=True))

print(parear(["Café", "Pão"], [650, 350]))
try:
    print(parear(["Café", "Pão"], [650]))
except ValueError:
    print("As colunas têm tamanhos diferentes.")
