class Carrinho:
    def __init__(self):
        self.valores = []

    def adicionar(self, valor):
        if valor <= 0:
            raise ValueError("Use um preço positivo")
        self.valores.append(valor)

    def total(self):
        return sum(self.valores)

a, b = Carrinho(), Carrinho()
a.adicionar(650)
a.adicionar(350)
print(a.total(), b.total())
