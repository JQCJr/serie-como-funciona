"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Só a biblioteca padrão. Nenhum comando usa a internet. Os comandos rodam na ordem
do volume, porque cada etapa usa o que a anterior gravou.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [line.split('#')[0].strip() for line in """
gerar.py
dados.py check
dados.py clean
dados.py split
modelo.py fit
modelo.py threshold
modelo.py test
modelo.py predict E384
busca.py search
busca.py search "Posso retirar meu livro no domingo?" --k 4
busca.py measure
agente.py run P01
agente.py run P02
agente.py run P10
agente.py run P10 --approve
agente.py eval
ataque.py show --attack A1 --defense nenhuma
ataque.py show --attack A3 --defense marcas --engine atento
ataque.py table
ataque.py table --engine atento
ataque.py legit
ponta.py
ponta.py --change
ponta.py --retrain
""".strip().split('\n')]


def nome(cmd):
    return re.sub(r'[^\w-]+', '_', cmd.replace('.py', '').replace(' --', ' ')).strip('_')


def rodar(cmd):
    r = subprocess.run([sys.executable, *shlex.split(cmd)], cwd=AQUI, capture_output=True,
                       text=True, encoding='utf-8')
    return (r.stdout + r.stderr).rstrip('\n')


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--write':
        (AQUI / 'esperado').mkdir(exist_ok=True)
        for cmd in COMANDOS:
            destino = AQUI / 'esperado' / f'{nome(cmd)}.txt'
            destino.write_text(rodar(cmd) + '\n', encoding='utf-8')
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
    print(f'comandos: {len(COMANDOS)} | iguais {iguais} | diferentes {len(COMANDOS) - iguais}')


if __name__ == '__main__':
    main()
