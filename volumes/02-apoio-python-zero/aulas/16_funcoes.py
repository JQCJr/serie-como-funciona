def subtotal(preco, quantidade):
    return preco * quantidade

cafe = subtotal(650, 2)
pao = subtotal(200, 3)
print(cafe + pao)
