class Carteira:
    def __init__(self, saldo):
        self.saldo = saldo

    def debitar(self, valor):
        if not 0 < valor <= self.saldo:
            raise ValueError("Débito inválido")
        self.saldo -= valor

lazer = Carteira(1000)
mercado = Carteira(2000)
lazer.debitar(350)
print(lazer.saldo, mercado.saldo)
