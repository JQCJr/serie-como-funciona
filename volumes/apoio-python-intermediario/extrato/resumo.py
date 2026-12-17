from collections.abc import Iterable

from .modelo import Compra

CATEGORIAS = {"café": "Alimentação", "pão": "Alimentação",
              "ônibus": "Transporte", "livro": "Cultura"}

def resumir(compras: Iterable[Compra], *, minimo: int = 0):
    totais: dict[str, int] = {}
    for compra in compras:
        if compra.centavos < minimo:
            continue
        nome = compra.descricao.strip().casefold()
        grupo = CATEGORIAS.get(nome, "Outros")
        totais[grupo] = totais.get(grupo, 0) + compra.centavos
    return sorted(totais.items(), key=lambda par: (-par[1], par[0]))
