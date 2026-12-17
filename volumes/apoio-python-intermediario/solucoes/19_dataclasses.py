from dataclasses import dataclass

@dataclass(frozen=True)
class Compra:
    centavos: int

    def __post_init__(self):
        if type(self.centavos) is not int or self.centavos <= 0:
            raise ValueError("Use centavos inteiros positivos")

for valor in [650, 0, True]:
    try:
        print(Compra(valor).centavos)
    except ValueError as erro:
        print(erro)
