import argparse

parser = argparse.ArgumentParser()
parser.add_argument("arquivo")
parser.add_argument("--minimo", type=int, default=0)
opcoes = parser.parse_args(["compras.json", "--minimo", "500"])
print(opcoes.arquivo, opcoes.minimo + 1)
