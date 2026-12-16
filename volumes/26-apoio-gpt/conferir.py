"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Os comandos dependem uns dos outros: cada etapa usa o que a anterior gravou. Na CPU
da montagem, o conjunto leva uns quatro minutos. Números decimais que diferem só
no arredondamento contam como iguais dentro da tolerância; inteiros, só se iguais.
"""

import re
import shlex
import subprocess
import sys
from pathlib import Path

import torch

AQUI = Path(__file__).resolve().parent
COMANDOS = [line.strip() for line in """
corpus.py build
corpus.py dedup
corpus.py split
bpe.py train
bpe.py encode "A feira abre aos domingos?"
bpe.py stats
gpt.py describe
gpt.py mask
gpt.py start
treinar.py
gerar.py "Título 401,"
gerar.py "Título 401," --temp 1.5
gerar.py "A feira abre aos domingos?" --n 2
treinar.py --data treino-com-repeticoes.txt --out modelo-repeticoes.pt
memoria.py
instrucao.py data
instrucao.py train
instrucao.py ask "Posso ir à feira no domingo?"
instrucao.py ask "Quantas páginas tem o título 777?"
preferencia.py pairs
preferencia.py train
preferencia.py train --pure
preferencia.py ask "Quantas páginas tem o título 777?"
preferencia.py ask "Quantas páginas tem o título 507?"
""".strip().split('\n')]
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?')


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
    return (r.stdout + r.stderr).rstrip('\n').split('\n')


def compara(a, b):
    """'igual', 'tolerância' ou 'diferente'. Tolerância: o mesmo texto, com números
    decimais a até duas unidades na última casa impressa; os inteiros, iguais."""
    if a == b:
        return 'igual'
    if NUM.sub('#', a) != NUM.sub('#', b):
        return 'diferente'
    for x, y in zip(NUM.findall(a), NUM.findall(b)):
        if '.' not in x and x != y:
            return 'diferente'  # inteiros: contagens e números de título, exatos
        casas = len(x.split('.')[1]) if '.' in x else 0
        if abs(float(x) - float(y)) > 2 * 10**-casas + 1e-9:
            return 'diferente'
    return 'tolerância'


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--write':
        (AQUI / 'esperado').mkdir(exist_ok=True)
        for cmd in COMANDOS:
            (AQUI / 'esperado' / f'{nome(cmd)}.txt').write_text(
                '\n'.join(rodar(cmd)) + '\n', encoding='utf-8'
            )
        print('esperado gravado |', len(COMANDOS), 'comandos')
        return
    print('torch', torch.__version__, '| Python', sys.version.split()[0])
    conta = {'igual': 0, 'tolerância': 0, 'diferente': 0}
    for cmd in COMANDOS:
        arquivo = AQUI / 'esperado' / f'{nome(cmd)}.txt'
        if not arquivo.exists():
            conta['diferente'] += 1
            print(f'falta      esperado/{arquivo.name}')
            continue
        esperado = arquivo.read_text(encoding='utf-8').rstrip('\n').split('\n')
        obtido = rodar(cmd)
        estados = [compara(a, b) for a, b in zip(esperado, obtido)] + (
            ['diferente'] if len(esperado) != len(obtido) else []
        )
        pior = (
            'diferente'
            if 'diferente' in estados
            else 'tolerância' if 'tolerância' in estados else 'igual'
        )
        conta[pior] += 1
        print(f'{pior:10s} python3 {cmd}')
        if pior == 'diferente':
            for a, b, e in zip(esperado, obtido, estados):
                if e == 'diferente':
                    print('   esperado:', a)
                    print('   obtido:  ', b)
                    break
    print(
        f"comandos: {len(COMANDOS)} | iguais {conta['igual']} | dentro da "
        f"tolerância {conta['tolerância']} | diferentes {conta['diferente']}"
    )


if __name__ == '__main__':
    main()
