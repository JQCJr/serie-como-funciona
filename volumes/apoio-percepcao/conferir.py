"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Antes, uma vez, com internet: python3 hub.py download. A conferência não usa a internet e roda na CPU.
Os tempos não são comparados: mudam de uma máquina para outra.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

import torch

AQUI = Path(__file__).resolve().parent
COMANDOS = [
    'hub.py cache', 'hub.py offline', 'pixels.py show', 'pixels.py prep',
    'detectar.py raw', 'detectar.py run', 'detectar.py match', 'detectar.py eval',
    'segmentar.py labels', 'segmentar.py run', 'segmentar.py run --photo gato-livros', 'segmentar.py eval',
    'fala.py show', 'fala.py mel', 'fala.py one', 'fala.py run', 'fala.py run --model base', 'fala.py norm',
    'fala.py lang', 'fala.py noise', 'feira.py photos', 'feira.py speech',
]
TEMPO = re.compile(r'^tempo')     # tempos mudam de uma máquina para outra
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?')


def rodar(cmd):
    r = subprocess.run([sys.executable, *shlex.split(cmd)], cwd=AQUI, capture_output=True, text=True)
    return (r.stdout + r.stderr).rstrip('\n').split('\n')


def numero(t):
    return float(t.rstrip('%'))


def unidade(t):
    """Valor de uma unidade na última casa impressa: 0.01 em 1.25; 1e-07 em 4.8e-06."""
    m, _, e = t.rstrip('%').partition('e')
    casas = len(m.split('.')[1]) if '.' in m else 0
    return 10.0 ** ((int(e) if e else 0) - casas)


def compara_linha(a, b):
    """'igual', 'tolerância' ou 'diferente'. Tolerância: o mesmo texto; números inteiros iguais;
    números decimais a até 2 unidades na última casa impressa, ou 0,1% do valor; números abaixo
    de 0,000001 nos dois lados contam como zero (resíduo de arredondamento)."""
    if a == b or (TEMPO.search(a) and TEMPO.search(b)):
        return 'igual'
    if NUM.sub('#', a) != NUM.sub('#', b):
        return 'diferente'
    for x, y in zip(NUM.findall(a), NUM.findall(b)):
        if x == y:
            continue
        if '.' not in x + y and 'e' not in x + y:
            return 'diferente'  # inteiros: contagens, números de título e de passo
        vx, vy = numero(x), numero(y)
        if abs(vx) < 1e-6 and abs(vy) < 1e-6:
            continue
        if abs(vx - vy) <= max(2 * unidade(x), 1e-3 * abs(vx)) * (1 + 1e-9):
            continue
        return 'diferente'
    return 'tolerância'

def main():
    if '--write' in sys.argv:          # só na montagem: grava as saídas esperadas
        for cmd in COMANDOS:
            nome = cmd.replace('.py', '').replace(' --', ' ').replace(' ', '_')
            (AQUI / 'esperado').mkdir(exist_ok=True)
            (AQUI / 'esperado' / f'{nome}.txt').write_text('\n'.join(rodar(cmd)) + '\n', encoding='utf-8')
            print('gravado', nome)
        return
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


if __name__ == '__main__':
    main()
