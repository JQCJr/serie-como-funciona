from dataclasses import dataclass

@dataclass(frozen=True)
class Compra:
    descricao: str
    centavos: int

    def __post_init__(self):
        if not isinstance(self.descricao, str) or not self.descricao.strip():
            raise ValueError("a descrição precisa de texto")
        if type(self.centavos) is not int or self.centavos <= 0:
            raise ValueError("centavos deve ser um inteiro positivo")

def em_reais(valor: int) -> str:
    sinal = "-" if valor < 0 else ""
    return f"R$ {sinal}{abs(valor) // 100},{abs(valor) % 100:02d}"
