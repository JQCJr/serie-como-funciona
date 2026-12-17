from pathlib import Path

from extrato.leitura import carregar
from extrato.modelo import em_reais
from extrato.resumo import resumir

def acima_do_subtotal(compras, *, piso):
    return [(grupo, valor) for grupo, valor in resumir(compras)
            if valor >= piso]

if __name__ == "__main__":
    compras = carregar(Path(__file__).with_name("dados") / "compras.json")
    for grupo, valor in acima_do_subtotal(compras, piso=900):
        print(f"{grupo}: {em_reais(valor)}")
