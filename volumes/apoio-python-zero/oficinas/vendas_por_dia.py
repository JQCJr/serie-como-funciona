import csv

def somar_por_dia(caminho):
    por_dia = {}
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        for linha in csv.DictReader(arquivo):
            dia = linha["data"]
            por_dia[dia] = por_dia.get(dia, 0) + int(linha["quantidade"])
    return por_dia

if __name__ == "__main__":
    por_dia = somar_por_dia("oficinas/vendas_feira.csv")
    total = 0
    melhor = ""
    for dia in por_dia:
        total += por_dia[dia]
        if melhor == "" or por_dia[dia] > por_dia[melhor]:
            melhor = dia
    print("Dias com venda:", len(por_dia))
    print("Unidades:", total)
    print("Média por dia com registro:", round(total / len(por_dia), 1))
    print("Melhor dia:", melhor, "com", por_dia[melhor])
