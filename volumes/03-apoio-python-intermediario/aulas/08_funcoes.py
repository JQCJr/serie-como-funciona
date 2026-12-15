def filtrar(itens, aceitar):
    return [item for item in itens if aceitar(item)]

def caro(compra):
    return compra[1] >= 500

itens = [("Café", 650), ("Pão", 350), ("Livro", 900)]
print(filtrar(itens, caro))
