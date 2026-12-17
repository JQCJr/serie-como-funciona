"""Roda os comandos do volume, na ordem, e compara as saídas com as da pasta
esperado.

Uso: python3 conferir.py
Os comandos dependem uns dos outros: cada etapa usa o que a anterior gravou. Na CPU
da montagem, o conjunto leva uns oito minutos. Números decimais que diferem só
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
grpo.py probe
grpo.py train
escala.py flops
escala.py chinchilla
escala.py memory
escala.py parallel
escala.py split
""".strip().split('\n')]
NUM = re.compile(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?')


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


def unidade(t):
    """Valor de uma unidade na última casa impressa: 0.01 em 1.25; 1e-07 em 4.8e-06."""
    m, _, e = t.rstrip('%').partition('e')
    casas = len(m.split('.')[1]) if '.' in m else 0
    return 10.0 ** ((int(e) if e else 0) - casas)


def compara(a, b):
    """'igual', 'tolerância' ou 'diferente'. Tolerância: o mesmo texto; números inteiros iguais;
    números decimais a até 2 unidades na última casa impressa, ou 0,1% do valor; números abaixo
    de 0,000001 nos dois lados contam como zero (resíduo de arredondamento)."""
    if a == b:
        return 'igual'
    if NUM.sub('#', a) != NUM.sub('#', b):
        return 'diferente'
    for x, y in zip(NUM.findall(a), NUM.findall(b)):
        if x == y:
            continue
        if '.' not in x + y and 'e' not in x + y:
            return 'diferente'  # inteiros: contagens, números de título e de passo
        vx, vy = float(x.rstrip('%')), float(y.rstrip('%'))
        if abs(vx) < 1e-6 and abs(vy) < 1e-6:
            continue
        if abs(vx - vy) <= max(2 * unidade(x), 1e-3 * abs(vx)) * (1 + 1e-9):
            continue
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
