from pathlib import Path

caminho = Path("compras_aula.txt")
with caminho.open("w", encoding="utf-8") as arquivo:
    arquivo.write("pão\n")
    arquivo.write("leite\n")

with caminho.open(encoding="utf-8") as arquivo:
    for linha in arquivo:
        print(linha.strip())
print(arquivo.closed)
