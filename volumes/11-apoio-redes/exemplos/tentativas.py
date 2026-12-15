import sys

sys.path.insert(0, ".")
from cliente import Falha, pedir

status, dados = pedir("GET", "/instavel", tentativas=3)
print("três tentativas:", status, dados)

try:
    pedir("GET", "/instavel")
except Falha as falha:
    print("uma tentativa:  ", falha)
