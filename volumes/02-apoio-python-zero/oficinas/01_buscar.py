def chave(texto):
    return " ".join(texto.split()).casefold()

def buscar(descricoes, termo):
    procurado = chave(termo)
    encontrados = []
    if procurado:
        for nome in descricoes:
            if procurado in chave(nome):
                encontrados.append(nome)
    return encontrados

nomes = ["  CAFÉ   com leite ", "Ônibus", "Café curto"]
print(buscar(nomes, " CAFÉ "))
print(buscar(nomes, " "))
