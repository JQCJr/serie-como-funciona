from functools import wraps

HISTORICO = []

def registrar(func):
    @wraps(func)
    def embrulho(*args, **kwargs):
        HISTORICO.append((func.__name__, args, kwargs))
        return func(*args, **kwargs)
    return embrulho

@registrar
def subtotal(preco, quantidade=1):
    return preco * quantidade

@registrar
def etiqueta(nome):
    return nome.strip().title()

subtotal(300, quantidade=3)
etiqueta(" café ")
for linha in HISTORICO:
    print(linha)
