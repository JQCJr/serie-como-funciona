from arquivo import carregar, salvar
from regras import exibir, novo_gasto

def principal():
    try:
        gastos = carregar()
    except (ValueError, OSError) as erro:
        print(f"Falha ao abrir os dados: {erro}")
        return

    while True:
        opcao = input("1 adicionar | 2 listar | 0 sair: ")
        if opcao == "0":
            break
        if opcao == "2":
            exibir(gastos)
        elif opcao == "1":
            nome = input("Descrição: ")
            valor = input("Centavos: ")
            try:
                gasto = novo_gasto(nome, valor)
                atualizados = gastos + [gasto]
                salvar(atualizados)
            except (ValueError, OSError) as erro:
                print(erro)
            else:
                gastos = atualizados
                print("Gasto salvo.")
        else:
            print("Escolha 1, 2 ou 0.")

if __name__ == "__main__":
    try:
        principal()
    except (KeyboardInterrupt, EOFError):
        print("\nAté logo.")
