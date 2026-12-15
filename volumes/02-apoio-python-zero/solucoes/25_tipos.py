def preco_valido(valor):
    return type(valor) is int and valor > 0

for caso in [650, "650", True, 0]:
    print(repr(caso), preco_valido(caso))
