def destaque(itens):
    totais = {}
    for nome, valor in itens:
        totais[nome] = totais.get(nome, 0) + valor
    if not totais:
        return None
    return max(totais.items(), key=lambda par: par[1])

print(destaque([("Café", 650), ("Ônibus", 480), ("Café", 350)]))
print(destaque([]))
