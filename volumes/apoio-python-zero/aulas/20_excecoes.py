texto = input("Quantas pessoas? ")
try:
    pessoas = int(texto)
except ValueError:
    print("Use um número inteiro.")
else:
    print("Convites:", pessoas + 1)
