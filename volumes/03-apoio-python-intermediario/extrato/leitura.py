import json
from pathlib import Path

from .modelo import Compra

def carregar(caminho: Path) -> list[Compra]:
    try:
        with caminho.open(encoding="utf-8-sig") as arquivo:
            dados = json.load(arquivo)
    except FileNotFoundError:
        raise ValueError(f"arquivo não encontrado: {caminho}") from None
    except json.JSONDecodeError as erro:
        aviso = f"{caminho} não é JSON válido (linha {erro.lineno})"
        raise ValueError(aviso) from erro
    if not isinstance(dados, list):
        raise ValueError("o histórico precisa ser uma lista")
    compras = []
    for pos, item in enumerate(dados, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Registro {pos}: esperava um objeto")
        try:
            compra = Compra(item["descricao"], item["centavos"])
        except KeyError as erro:
            raise ValueError(f"Registro {pos}: falta {erro.args[0]}") from erro
        except ValueError as erro:
            raise ValueError(f"Registro {pos}: {erro}") from erro
        compras.append(compra)
    return compras
