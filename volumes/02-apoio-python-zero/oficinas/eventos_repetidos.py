import csv

def contar_eventos(caminho):
    vezes = {}
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        for numero, linha in enumerate(csv.DictReader(arquivo), start=2):
            evento = linha["id_evento"]
            linhas = vezes.get(evento, [])
            linhas.append(numero)
            vezes[evento] = linhas
    return vezes

if __name__ == "__main__":
    vezes = contar_eventos("oficinas/vendas_feira.csv")
    print("Eventos diferentes:", len(vezes))
    for evento, linhas in vezes.items():
        if len(linhas) > 1:
            print(evento, "aparece nas linhas", linhas)
