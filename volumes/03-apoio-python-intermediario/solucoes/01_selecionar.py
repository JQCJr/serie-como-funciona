def etiquetas(compras, minimo):
    resultado = []
    for nome, valor in compras:
        if valor >= minimo:
            resultado.append(f"{nome} ({valor} ct)")
    return resultado

itens = [("Café", 650), ("Pão", 350), ("Ônibus", 480)]
print(etiquetas(itens, 480))
print(etiquetas(itens, 651))
