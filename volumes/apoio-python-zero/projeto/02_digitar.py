gastos = []
while True:
    nome = input("Descrição (Return para somar): ").strip()
    if nome == "":
        break
    try:
        valor = int(input("Centavos: "))
    except ValueError:
        print("Digite centavos inteiros.")
        continue
    if valor <= 0:
        print("Use um valor maior que zero.")
        continue
    gastos.append({"descricao": nome, "centavos": valor})

total = 0
for gasto in gastos:
    print(gasto["descricao"], gasto["centavos"])
    total += gasto["centavos"]

print(f"Total: R$ {total // 100},{total % 100:02d}")
