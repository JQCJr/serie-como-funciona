from pathlib import Path

caminho = Path("lista_aula.txt")
caminho.write_text("pão\nleite\n", encoding="utf-8")
with caminho.open("a", encoding="utf-8") as arquivo:
    arquivo.write("uva\n")

linhas = 0
with caminho.open(encoding="utf-8") as arquivo:
    for linha in arquivo:
        linhas += 1
print(linhas)
