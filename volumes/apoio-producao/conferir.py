"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Os modelos do volume 30 precisam estar no cache. A conferência não usa a internet.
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
    'continuo.py',
    'ambiente.py diff manifestos/montagem.json manifestos/exemplo-colega.json', 'empacotar.py check',
    'testar.py', 'ci.py', 'ci.py --change corte', 'monitor.py weeks', 'monitor.py weeks --strip',
    'monitor.py sample 7', 'implantar.py demo', 'implantar.py pairs',
]
MEDIDAS = ['ambiente.py check', 'carga.py compare', 'lote.py', 'llm.py ttft']
GPU = ['lote.py --device mps', 'llm.py ttft --device mps', 'llm.py cache --device mps']
TEMPO = re.compile(r'( ms\b|\d s \||tokens por segundo|^tempo|sha256)')
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?')
PACOTE_RESUMO = re.compile(r'(?<=-)[0-9a-f]{12}(?=\.zip)')  # o resumo no nome do pacote depende dos bits do treino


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
    a, b = PACOTE_RESUMO.sub('#', a), PACOTE_RESUMO.sub('#', b)
    if a == b:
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
