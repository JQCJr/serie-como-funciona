"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Os modelos do volume 26 precisam estar no cache. A conferência não usa a internet.
Depois de comparar, roda as medidas de tempo e mostra as saídas por inteiro: elas mudam de uma
máquina para outra e não são comparadas. Num Mac com chip da Apple, roda também as da GPU.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

import torch

AQUI = Path(__file__).resolve().parent
COMANDOS = [
    'modelo.py train', 'modelo.py card', 'modelo.py predict "Tem estacionamento?"', 'servir.py demo',
    'fila.py', 'cache.py', 'quantizar.py', 'observar.py', 'versao.py train', 'versao.py compare', 'llm.py cache',
]
MEDIDAS = ['carga.py compare', 'lote.py', 'llm.py ttft']
GPU = ['lote.py --device mps', 'llm.py ttft --device mps', 'llm.py cache --device mps']
TEMPO = re.compile(r'( ms\b|\d s \||tokens por segundo|^tempo|sha256)')
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?')


def rodar(cmd):
    r = subprocess.run([sys.executable, *shlex.split(cmd)], cwd=AQUI, capture_output=True, text=True)
    return (r.stdout + r.stderr).rstrip('\n').split('\n')


def numero(t):
    return float(t.rstrip('%'))


def compara_linha(a, b):
    """'igual', 'tolerância' ou 'diferente'."""
    if a == b or (TEMPO.search(a) and TEMPO.search(b)):
        return 'igual'
    if NUM.sub('#', a) != NUM.sub('#', b):
        return 'diferente'
    for x, y in zip(NUM.findall(a), NUM.findall(b)):
        if x == y:
            continue
        vx, vy = numero(x), numero(y)
        casas = len(x.split('.')[1].rstrip('%')) if '.' in x and 'e' not in x else 0
        if abs(vx) < 1e-6 and abs(vy) < 1e-6:
            continue
        if abs(vx - vy) <= max(2 * 10 ** -casas, 1e-3 * abs(vx)):
            continue
        return 'diferente'
    return 'tolerância'


def main():
    contagem = {'igual': 0, 'tolerância': 0, 'diferente': 0}
    print('torch', torch.__version__, '| Python', sys.version.split()[0])
    for cmd in COMANDOS:
        nome = re.sub(r'[^\w-]+', '_', cmd.replace('.py', '').replace(' --', ' ')).strip('_')
        esperado = (AQUI / 'esperado' / f'{nome}.txt').read_text(encoding='utf-8').rstrip('\n').split('\n')
        saida = rodar(cmd)
        estados = [compara_linha(a, b) for a, b in zip(esperado, saida)]
        if len(esperado) != len(saida):
            estados.append('diferente')
        pior = 'diferente' if 'diferente' in estados else 'tolerância' if 'tolerância' in estados else 'igual'
        contagem[pior] += 1
        print(f'{pior:10s} python3 {cmd}')
        if pior != 'igual':
            for a, b, e in zip(esperado, saida, estados):
                if e != 'igual':
                    print('   esperado:', a)
                    print('   obtido:  ', b)
    print(f"comandos: {len(COMANDOS)} | iguais {contagem['igual']} | iguais dentro da tolerância "
          f"{contagem['tolerância']} | diferentes {contagem['diferente']}")
    for cmd in MEDIDAS:
        print(f'\n$ python3 {cmd}')
        print('\n'.join(rodar(cmd)))
    if not torch.backends.mps.is_available():
        print('\nMPS indisponível: os comandos da GPU ficaram de fora.')
        return
    for cmd in GPU:
        print(f'\n$ python3 {cmd}')
        print('\n'.join(rodar(cmd)))


if __name__ == '__main__':
    main()
