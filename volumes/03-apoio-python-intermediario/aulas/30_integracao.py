from pathlib import Path
from tempfile import TemporaryDirectory

def ler_total(caminho):
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    return sum(int(linha) for linha in linhas)

with TemporaryDirectory() as pasta:
    entrada = Path(pasta) / "precos.txt"
    entrada.write_text("650\n350\n", encoding="utf-8")
    print(ler_total(entrada), entrada.exists())
print(entrada.exists())
