"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Só a biblioteca padrão; o simulador roda na própria máquina. Leva poucos segundos.
"""

import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [linha.strip() for linha in """
feira.py search "Posso ir à feira no domingo?"
feira.py search "Posso levar meu cachorro?"
simulador.py models
cliente.py show
app.py request "Quanto custa o título 412?"
app.py ask "Quanto custa o título 912?" --prompt v1
app.py ask "Quanto custa o título 912?" --prompt v2
app.py ask "Tem estacionamento?" --prompt v3
app.py ask "Tem estacionamento?" --prompt v4
casos.py build
avaliar.py --prompt v1
avaliar.py --prompt v2
avaliar.py --prompt v3
avaliar.py --prompt v4
avaliar.py --prompt v4 --reps 5 --temp 1
avaliar.py --prompt v4 --schema
avaliar.py --prompt v2 --schema
comparar.py sim-pequeno-v2-dev sim-pequeno-v4-dev
avaliar.py --prompt v4 --model sim-pequeno-2
comparar.py sim-pequeno-v4-dev sim-pequeno-2-v4-dev
avaliar.py --prompt v4 --tolerant
avaliar.py --prompt v4 --model sim-pequeno-2 --tolerant
comparar.py sim-pequeno-v4-dev-tol sim-pequeno-2-v4-dev-tol
avaliar.py --prompt v4 --model sim-grande
custo.py table sim-pequeno-v2-dev sim-pequeno-v4-dev sim-grande-v4-dev
custo.py context
custo.py truncate
avaliar.py --set teste --prompt v4 --tolerant
avaliar.py --set teste --prompt v4 --model sim-grande --tolerant
externo.py margin
externo.py contamination
externo.py judge
""".strip().split('\n')]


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
        esperado = (
            (AQUI / 'esperado' / f'{nome(cmd)}.txt')
            .read_text(encoding='utf-8')
            .rstrip('\n')
        )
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


if __name__ == '__main__':
    main()
