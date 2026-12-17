from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Compra:
    descricao: str
    centavos: int

original = Compra("Café", 650)
simulada = replace(original, centavos=600)
print(original.centavos, simulada.centavos)
print(original == Compra("Café", 650))
