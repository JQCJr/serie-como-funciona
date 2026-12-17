def novo_gasto(descricao, entrada):
    descricao = descricao.strip()
    if not descricao:
        raise ValueError("Escreva uma descrição.")
    try:
        centavos = int(entrada)
    except ValueError:
        raise ValueError("Digite centavos inteiros.") from None
    if centavos <= 0:
        raise ValueError("Use um valor maior que zero.")
    return {"descricao": descricao, "centavos": centavos}

def em_reais(centavos):
    sinal = ""
    if centavos < 0:
        sinal = "-"
        centavos = -centavos
    reais = centavos // 100
    resto = centavos % 100
    return f"R$ {sinal}{reais},{resto:02d}"

def exibir(gastos):
    total = 0
    for gasto in gastos:
        nome = gasto["descricao"]
        valor = gasto["centavos"]
        print(f"{nome} | {em_reais(valor)}")
        total += valor
    print(f"Total | {em_reais(total)}")
