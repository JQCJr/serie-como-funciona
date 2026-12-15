texto = "Ação"
dados = texto.encode("utf-8")
print(len(texto), "caracteres,", len(dados), "bytes")
print(dados)
print(dados.decode("utf-8"))
print(dados.decode("latin-1"))
