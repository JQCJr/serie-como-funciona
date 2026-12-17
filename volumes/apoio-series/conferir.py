"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Só a biblioteca padrão. Leva cerca de um minuto. As vendas são geradas com
random(), que dá a mesma sequência em qualquer versão do Python.
"""

import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [linha.strip() for linha in """
calendario.py 2026
vendas.py show
vendas.py week
vendas.py month
vendas.py events
medir.py example
medir.py baselines
decompor.py ma
decompor.py weekday
decompor.py month
suavizar.py steps
suavizar.py grid
suavizar.py eval
regressao.py fit
regressao.py eval
regressao.py worst
validar.py backtest
validar.py interval
feira.py june
feira.py stock
feira.py channel
causal.py yoy
causal.py before
causal.py model
causal.py placebo
causal.py control
causal.py did
causal.py truth
causal.py seeds
""".strip().split('\n')]
NAO_COMPARADOS = []


def nome(cmd):
    return re.sub(
        r'[^\w-]+', '_', cmd.replace('.py', '').replace(' --', ' ')
    ).strip('_')


def rodar(cmd):
    r = subprocess.run(
        [sys.executable, *shlex.split(cmd)],
        cwd=AQUI,
        capture_output=True,
        text=True,
        encoding='utf-8',
    )
    return (r.stdout + r.stderr).rstrip('\n')


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--write':
        (AQUI / 'esperado').mkdir(exist_ok=True)
        for cmd in COMANDOS:
            (AQUI / 'esperado' / f'{nome(cmd)}.txt').write_text(
                rodar(cmd) + '\n', encoding='utf-8'
            )
        print('esperado gravado |', len(COMANDOS), 'comandos')
        return
    print('Python', sys.version.split()[0])
    iguais = 0
    for cmd in COMANDOS:
        arquivo = AQUI / 'esperado' / f'{nome(cmd)}.txt'
        esperado = arquivo.read_text(encoding='utf-8').rstrip('\n')
        obtido = rodar(cmd)
        ok = obtido == esperado
        iguais += ok
        print(f'{"igual" if ok else "diferente":10s} python3 {cmd}')
        if not ok:
            for a, b in zip(esperado.split('\n'), obtido.split('\n')):
                if a != b:
                    print('   esperado:', a)
                    print('   obtido:  ', b)
                    break
    print(
        f'comandos: {len(COMANDOS)} | iguais {iguais} | diferentes '
        f'{len(COMANDOS) - iguais}'
    )
    for cmd in NAO_COMPARADOS:
        print(f'\n$ python3 {cmd}   (não comparado)')
        print(rodar(cmd))


if __name__ == '__main__':
    main()
