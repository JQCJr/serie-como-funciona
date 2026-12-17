"""Roda os comandos do volume e compara as saídas com as da pasta esperado.

Uso: python3 conferir.py
Só a biblioteca padrão. Nenhum comando usa a internet. Os comandos rodam na ordem
do volume: os outros modos de registro.py leem o que registro.py write gravou, e
rewrite lê também as âncoras de anchor.
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
COMANDOS = [line.split('#')[0].strip() for line in """
ficha.py
impacto.py
registro.py write
registro.py verify
registro.py tamper
registro.py trace S05E015
registro.py anchor
registro.py rewrite
revisao.py band
revisao.py bias
disjuntor.py weeks
disjuntor.py backtest
disjuntor.py cost
disjuntor.py blind
incidente.py
efeitos.py effect
efeitos.py appeal
efeitos.py groups
sensibilidade.py review
sensibilidade.py effect
sensibilidade.py drift
sensibilidade.py appeal
""".strip().split('\n')]


def nome(cmd):
    limpo = cmd.replace('.py', '').replace(' --', ' ')
    return re.sub(r'[^\w-]+', '_', limpo).strip('_')


def rodar(cmd):
    r = subprocess.run([sys.executable, *shlex.split(cmd)], cwd=AQUI,
                       capture_output=True, text=True, encoding='utf-8')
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
    print(f'comandos: {len(COMANDOS)} | iguais {iguais} | '
          f'diferentes {len(COMANDOS) - iguais}')


if __name__ == '__main__':
    main()
