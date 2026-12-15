def filtrar(itens, aceitar):
    return [item for item in itens if aceitar(item)]

def comeca_com_c(compra):
    return compra[0].casefold().startswith("c")

itens = [("Café", 650), ("Pão", 350), ("Chá", 400)]
print(filtrar(itens, comeca_com_c))
print(filtrar(itens, lambda compra: compra[1] < 500))
