"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Num Mac com chip da Apple, roda também os comandos da GPU e mostra as saídas por inteiro.
Tempos não são comparados: mudam de uma máquina para outra e de uma execução para outra.
"""
import re
import subprocess
import sys
from pathlib import Path

import torch

AQUI = Path(__file__).resolve().parent
COMANDOS = [
    'tensores.py shape', 'tensores.py strides', 'tensores.py broadcast', 'tensores.py dtype',
    'tensores.py random', 'tensores.py speed',
    'autograd.py derivative', 'autograd.py graph', 'autograd.py accumulate', 'autograd.py nograd',
    'autograd.py check', 'autograd.py network',
    'treino.py module', 'treino.py loss', 'treino.py compare', 'treino.py loop', 'treino.py loop --forget-zero-grad', 'treino.py optim', 'treino.py dropout',
    'treino.py save', 'conv.py same', 'conv.py train', 'conv.py shapes', 'conv.py scale --device cpu',
]
GPU = ['mps.py check', 'mps.py move', 'mps.py float64', 'mps.py sync', 'mps.py sweep', 'mps.py train',
       'mps.py memory', 'treino.py loop --device mps', 'conv.py scale --device mps',
       'conv.py scale --device cpu --batch 256', 'conv.py scale --device mps --batch 256']
TEMPO = re.compile(r'( ms\b|\d s \||imagens por segundo|GFLOP|^razão|^tempo)')
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?')


def rodar(cmd):
    r = subprocess.run([sys.executable, *cmd.split()], cwd=AQUI, capture_output=True, text=True)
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
        nome = cmd.replace('.py', '').replace(' --', ' ').replace(' ', '_')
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
    if not torch.backends.mps.is_available():
        print('MPS indisponível: os comandos da GPU ficaram de fora.')
        return
    for cmd in GPU:
        print(f'\n$ python3 {cmd}')
        print('\n'.join(rodar(cmd)))


if __name__ == '__main__':
    main()
