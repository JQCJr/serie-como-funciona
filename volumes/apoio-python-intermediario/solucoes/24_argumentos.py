import argparse

def minimo(texto):
    try:
        valor = int(texto)
    except ValueError as erro:
        raise argparse.ArgumentTypeError("Use um inteiro") from erro
    if valor < 0:
        raise argparse.ArgumentTypeError("Use zero ou mais")
    return valor

parser = argparse.ArgumentParser()
parser.add_argument("--minimo", type=minimo, default=0)
print(parser.parse_args(["--minimo", "480"]).minimo)
try:
    minimo("-1")
except argparse.ArgumentTypeError as erro:
    print(erro)
