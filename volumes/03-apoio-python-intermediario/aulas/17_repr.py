class Carteira:
    def __init__(self, saldo):
        self._saldo = saldo

    def __repr__(self):
        return f"Carteira(saldo={self._saldo})"

    @property
    def saldo(self):
        return self._saldo

lazer = Carteira(2000)
print(lazer)
print([lazer])
print(lazer.saldo)
try:
    lazer.saldo = 0
except AttributeError:
    print("AttributeError")
