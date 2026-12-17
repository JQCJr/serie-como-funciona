class Carteira:
    def __init__(self, saldo):
        self.saldo = saldo

    def __repr__(self):
        return f"Carteira(saldo={self.saldo})"

    @property
    def saldo(self):
        return self._saldo

    @saldo.setter
    def saldo(self, valor):
        if type(valor) is not int or valor < 0:
            raise ValueError("Saldo inválido")
        self._saldo = valor

c = Carteira(2000)
c.saldo = 1350
print(c)
for ruim in [-1, "10"]:
    try:
        c.saldo = ruim
    except ValueError as erro:
        print(erro, repr(ruim))
print(c)
