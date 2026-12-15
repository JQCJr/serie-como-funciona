compras = [("Pão", 350), ("Suco", 650), ("Café", 650)]

def valor(compra):
    return compra[1]

por_valor = sorted(compras, key=valor, reverse=True)
print(por_valor)
print(compras[0])
