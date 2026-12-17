import argparse
import sys
from pathlib import Path

from .leitura import carregar
from .modelo import em_reais
from .resumo import resumir
from .saida import exportar

def main(argv=None):
    parser = argparse.ArgumentParser(prog="extrato")
    parser.add_argument("historico", type=Path)
    parser.add_argument("--minimo", type=int, default=0)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args(argv)
    if args.minimo < 0:
        parser.error("--minimo precisa ser zero ou positivo")
    try:
        if args.csv and args.csv.resolve() == args.historico.resolve():
            parser.error("escolha um destino diferente do histórico")
        linhas = resumir(carregar(args.historico), minimo=args.minimo)
        if args.csv:
            exportar(linhas, args.csv)
    except (OSError, ValueError) as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    for categoria, valor in linhas:
        print(f"{categoria}: {em_reais(valor)}")
    print(f"Total: {em_reais(sum(v for _, v in linhas))}")
    return 0
