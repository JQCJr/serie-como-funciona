import argparse

def somar(args):
    return sum(v for v in args.valores if v >= args.minimo)

def contar(args):
    return len(args.valores)

def analisar(linha):
    parser = argparse.ArgumentParser(prog="contas")
    modos = parser.add_subparsers(dest="modo", required=True)
    p = modos.add_parser("somar", help="soma os valores a partir de um mínimo")
    p.add_argument("valores", type=int, nargs="+")
    p.add_argument("--minimo", type=int, default=0)
    p.set_defaults(funcao=somar)
    p = modos.add_parser("contar", help="conta os valores")
    p.add_argument("valores", type=int, nargs="+")
    p.set_defaults(funcao=contar)
    args = parser.parse_args(linha)
    return args.funcao(args)

print(analisar(["somar", "650", "350", "--minimo", "480"]))
print(analisar(["contar", "650", "350"]))
try:
    analisar(["contar", "650", "--minimo", "480"])
except SystemExit as saida:
    print("código", saida.code)
