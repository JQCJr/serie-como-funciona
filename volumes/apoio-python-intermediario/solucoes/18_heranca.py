class Carteira:
    def __init__(self, saldo):
        self.saldo = saldo

    def debitar(self, valor):
        if valor > self.saldo:
            raise ValueError("Saldo insuficiente")
        self.saldo -= valor

class CarteiraComHistorico(Carteira):
    def __init__(self, saldo):
        super().__init__(saldo)
        self.debitos = []

    def debitar(self, valor):
        super().debitar(valor)
        self.debitos.append(valor)

c = CarteiraComHistorico(1000)
c.debitar(650)
try:
    c.debitar(480)
except ValueError as erro:
    print(erro)
print(c.saldo, c.debitos)
