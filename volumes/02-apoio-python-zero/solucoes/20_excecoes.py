texto = input("Quantidade? ")
try:
    n = int(texto)
except ValueError:
    print("Formato inválido")
else:
    if n <= 0:
        print("Valor inválido")
    else:
        print("Aceito")
