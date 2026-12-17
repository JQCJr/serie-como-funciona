import argparse

def somar(args):
    return sum(args.valores)

def maior(args):
    return max(args.valores)

parser = argparse.ArgumentParser(prog="contas")
modos = parser.add_subparsers(dest="modo", required=True)
for nome, funcao in [("somar", somar), ("maior", maior)]:
    p = modos.add_parser(nome)
    p.add_argument("valores", type=int, nargs="+")
    p.set_defaults(funcao=funcao)

for linha in (["somar", "650", "480"], ["maior", "650", "480"]):
    args = parser.parse_args(linha)
    print(args.modo, args.funcao(args))
