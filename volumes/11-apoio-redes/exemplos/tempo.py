import sys
import time

sys.path.insert(0, ".")
from cliente import Falha, pedir

for limite in (3, 0.4):
    inicio = time.monotonic()
    try:
        status, dados = pedir("GET", "/lento?s=1", limite=limite)
        print(f"limite {limite} s:", status, dados)
    except Falha as falha:
        print(f"limite {limite} s:", falha)
    print("   esperou menos de 1 s:", time.monotonic() - inicio < 1)
