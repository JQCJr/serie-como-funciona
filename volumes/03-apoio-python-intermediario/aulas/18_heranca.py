class Carteira:
    def __init__(self, saldo):
        self.saldo = saldo

    def debitar(self, valor):
        if valor > self.saldo:
            raise ValueError("Saldo insuficiente")
        self.saldo -= valor

class CarteiraComLimite(Carteira):
    def __init__(self, saldo, limite):
        super().__init__(saldo)
        self.limite = limite

    def debitar(self, valor):
        if valor > self.limite:
            raise ValueError("Acima do limite por compra")
        super().debitar(valor)

c = CarteiraComLimite(2000, limite=1000)
c.debitar(650)
print(c.saldo, isinstance(c, Carteira))
try:
    c.debitar(1200)
except ValueError as erro:
    print(erro)
