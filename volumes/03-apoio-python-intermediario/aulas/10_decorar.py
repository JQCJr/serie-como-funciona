from functools import wraps

def contar(func):
    @wraps(func)
    def embrulho(*args, **kwargs):
        embrulho.chamadas += 1
        return func(*args, **kwargs)
    embrulho.chamadas = 0
    return embrulho

@contar
def subtotal(preco, quantidade=1):
    return preco * quantidade

print(subtotal(650), subtotal(300, quantidade=3))
print(subtotal.__name__, subtotal.chamadas)
