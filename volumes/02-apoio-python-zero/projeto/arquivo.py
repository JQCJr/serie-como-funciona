import json
from pathlib import Path

ARQUIVO = Path(__file__).with_name("gastos.json")

def carregar():
    try:
        texto = ARQUIVO.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    try:
        gastos = json.loads(texto)
    except json.JSONDecodeError:
        raise ValueError("gastos.json não contém JSON válido.") from None
    if not isinstance(gastos, list):
        raise ValueError("Era esperada uma lista.")
    for gasto in gastos:
        if not isinstance(gasto, dict):
            raise ValueError("Registro inválido.")
        nome = gasto.get("descricao")
        valor = gasto.get("centavos")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("Descrição inválida.")
        if type(valor) is not int or valor <= 0:
            raise ValueError("Valor inválido.")
    return gastos

def salvar(gastos):
    texto = json.dumps(gastos, ensure_ascii=False, indent=2)
    temporario = ARQUIVO.with_suffix(".tmp")
    temporario.write_text(texto, encoding="utf-8")
    temporario.replace(ARQUIVO)
