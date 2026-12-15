def anunciar(funcao):
    print("Preparando", funcao.__name__)
    def executar(valor):
        print("Chamando", funcao.__name__)
        return funcao(valor)
    return executar

def somar(valor):
    return valor + 50

somar = anunciar(somar)
print(somar(650))
