def registrar(nome, historico=None):
    if historico is None:
        historico = []
    historico.append(nome)
    return historico

print(registrar("Café"), registrar("Pão"))
externo = []
registrar("Ônibus", externo)
print(externo)
