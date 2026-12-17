"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Só a biblioteca padrão. Leva poucos segundos.
"""

import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [linha.strip() for linha in """
gerar.py
explorar.py matrix
explorar.py tail
explorar.py split
popular.py
vizinhos.py similar T021
vizinhos.py similar T064
vizinhos.py eval
notas.py baseline
notas.py factor
notas.py factor --k 1
bpr.py train
bpr.py neighbors T064
frio.py clients
frio.py titles
sinopses.py
texto.py show
texto.py eval
texto.py cold
ciclo.py
efeito.py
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
