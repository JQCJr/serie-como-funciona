"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Só a biblioteca padrão. Leva menos de dez segundos. Dois comandos não são
comparados: custo.py time mede segundos, que dependem da máquina, e ordenar.py
sorted conta comparações do sorted, que mudam com a versão do Python.
"""

import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [linha.strip() for linha in """
catalogo.py
custo.py grow
custo.py append
busca.py linear L75870
busca.py linear L71630
busca.py binary L71630
busca.py missing
busca.py range 30 35
recursao.py trace
recursao.py depth
ordenar.py compare
ordenar.py keys
ordenar.py bound
dispersao.py table
dispersao.py load
dispersao.py bad
dispersao.py set
dispersao.py bloom
filas.py stack
filas.py queue
filas.py top
filas.py priority
arvores.py bst
arvores.py trie "Chuva, v"
arvores.py index chuva farol
arvores.py edit "Chuva, vneto e farol"
grafos.py bfs
grafos.py dfs
grafos.py dijkstra
dinamica.py ways
dinamica.py shelf
escala.py attention
escala.py knn
""".strip().split('\n')]
NAO_COMPARADOS = ['custo.py time', 'ordenar.py sorted']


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
