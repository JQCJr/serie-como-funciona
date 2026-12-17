def procurar(itens: dict[str, int], nome: str) -> int | None:
    return itens.get(nome)

dados = {"Crédito de teste": 0, "Café": 650}
for nome in ["Café", "Crédito de teste", "Livro"]:
    valor = procurar(dados, nome)
    if valor is None:
        print("ausente")
    else:
        print(valor)
