def anunciar(funcao):
    print("Preparando", funcao.__name__)
    def executar(valor):
        print("Chamando", funcao.__name__)
        return funcao(valor)
    return executar

@anunciar
def somar(valor):
    return valor + 50

print(somar(650))
print(somar(350))
