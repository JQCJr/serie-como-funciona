import sys
from pathlib import Path

print(Path(__file__).name)
print(sys.argv[1:])
if len(sys.argv) != 2:
    sys.exit("Uso: python3 aulas/27_argumentos.py LIMITE")
limite = int(sys.argv[1])
print("Limite em centavos:", limite)
