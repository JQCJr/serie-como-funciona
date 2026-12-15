"""Compare a saída original com as tabelas de referência desta edição."""

import argparse
import csv
import json
from pathlib import Path
from preparar import RAIZ


def ler_csv(arquivo):
    with arquivo.open(encoding='utf-8', newline='') as f:
        return list(csv.reader(f))


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.parse_args()
    print(f'Pasta lida: {RAIZ / "saida"}')
    print(f'Referência: {RAIZ / "referencia"}')
    for ref in sorted((RAIZ / 'referencia').iterdir()):
        alvo = RAIZ / 'saida' / ref.name
        if not alvo.exists():
            raise SystemExit(
                f'Falta {alvo.name} em saida/. Execute preparar.py primeiro.'
            )
        if ref.suffix == '.csv':
            igual = ler_csv(alvo) == ler_csv(ref)
        else:
            igual = json.loads(alvo.read_text(encoding='utf-8')) == json.loads(
                ref.read_text(encoding='utf-8')
            )
        if not igual:
            raise SystemExit(
                f'{ref.name} diverge da referência. '
                'Confira a entrada e a versão do código.'
            )
        print('OK', ref.name)
    print('A reprodução coincide com a base de referência.')


if __name__ == '__main__':
    main()
