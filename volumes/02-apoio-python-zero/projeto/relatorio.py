from arquivo import carregar
from orcamento import resumir
from regras import em_reais

def relatar():
    try:
        gastos = carregar()
    except (ValueError, OSError) as erro:
        print(f"Falha ao abrir os dados: {erro}")
        return
    total, saldo = resumir(gastos, 1000)
    print("Gasto:", em_reais(total))
    if saldo > 0:
        print("Disponível:", em_reais(saldo))
    elif saldo == 0:
        print("Limite atingido.")
    else:
        print("Acima do orçamento:", em_reais(-saldo))

if __name__ == "__main__":
    relatar()
