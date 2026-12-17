import sys

if len(sys.argv) != 3:
    sys.exit("Uso: python3 solucoes/27_argumentos.py A B")
print(int(sys.argv[1]) + int(sys.argv[2]))
