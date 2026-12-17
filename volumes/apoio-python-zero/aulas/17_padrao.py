def subtotal(preco, quantidade=1):
    return preco * quantidade

print(subtotal(650))
print(subtotal(300, 3))
print(subtotal(quantidade=2, preco=480))
