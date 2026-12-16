"""A máquina e a rotina: permissões de arquivo, segredos no código e cópias.

Uso: python3 maquina.py permissoes | segredos | copia | pacotes
"""

import hashlib
import os
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path

from resumo import comparar, manifesto

BASE = Path(__file__).resolve().parent

PADROES = [
    ('senha escrita no código', re.compile(r'(?i)senha\w*\s*=\s*["\'][^"\']+["\']')),
    ('chave com formato de provedor', re.compile(r'AKIA[0-9A-Z]{16}')),
    ('chave privada', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),
]


def procurar_segredos(pasta):
    """Lê cada arquivo de texto da pasta e aponta as linhas que casam com um padrão."""
    achados = []
    for arquivo in sorted(pasta.iterdir()):
        for n, linha in enumerate(arquivo.read_text(encoding='utf-8').splitlines(), 1):
            for nome, padrao in PADROES:
                if padrao.search(linha):
                    achados.append((arquivo.name, n, nome))
    return achados


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'permissions'
    if modo == 'permissions':
        with tempfile.TemporaryDirectory() as tmp:
            casos = [('aviso.txt', 0o644), ('chave.pem', 0o600), ('rodar.sh', 0o755),
                     ('aberto.txt', 0o666)]
            print('arquivo | modo | dono | grupo | outros')
            for nome, modo_octal in casos:
                caminho = Path(tmp) / nome
                caminho.write_text('exemplo\n')
                os.chmod(caminho, modo_octal)
                texto = stat.filemode(caminho.stat().st_mode)
                print(f'{nome} | {modo_octal:o} | {texto[1:4]} | {texto[4:7]} | {texto[7:10]}')
    elif modo == 'secrets':
        for arquivo, linha, nome in procurar_segredos(BASE / 'projeto'):
            print(f'{arquivo}:{linha} | {nome}')
        print('arquivos sem achado |', ' '.join(
            p.name for p in sorted((BASE / 'projeto').iterdir())
            if p.name not in {a for a, _, _ in procurar_segredos(BASE / 'projeto')}))
    elif modo == 'packages':
        # Um arquivo de requisitos com o resumo de cada pacote, e três entregas do repositório.
        entregas = {
            'leitor-1.4.2': b'codigo do pacote leitor, versao 1.4.2',
            'graficos-0.9.0': b'codigo do pacote graficos, versao 0.9.0',
        }
        fixados = {nome: hashlib.sha256(dados).hexdigest() for nome, dados in entregas.items()}
        for nome, resumo in fixados.items():
            print(f'requisito | {nome} | sha256 {resumo[:16]}…')
        chegou = dict(entregas)
        chegou['graficos-0.9.0'] = entregas['graficos-0.9.0'] + b' + uma linha a mais'
        chegou['grafico-0.9.0'] = b'pacote de nome parecido, publicado por outra pessoa'
        for nome, dados in chegou.items():
            if nome not in fixados:
                print(f'entrega | {nome} | recusada: não está nos requisitos')
            elif hashlib.sha256(dados).hexdigest() != fixados[nome]:
                print(f'entrega | {nome} | recusada: o resumo não confere')
            else:
                print(f'entrega | {nome} | aceita')
    elif modo == 'backup':
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / 'documentos'
            copia = Path(tmp) / 'copia'
            shutil.copytree(BASE / 'documentos', original)
            shutil.copytree(original, copia)
            lista = manifesto(original)
            print(f'1. cópia feita | {len(lista)} arquivos | manifesto guardado junto')
            for arquivo in original.iterdir():          # o desastre: tudo embaralhado
                arquivo.write_bytes(bytes(b ^ 0x5A for b in arquivo.read_bytes()))
            estragados = [l for l in comparar(lista, manifesto(original)) if 'alterado' in l]
            print(f'2. desastre | {len(estragados)} arquivos alterados no original')
            ainda_boa = all('igual' in l for l in comparar(lista, manifesto(copia)))
            print(f'3. a cópia confere com o manifesto | {ainda_boa}')
            for arquivo in copia.iterdir():
                shutil.copy(arquivo, original / arquivo.name)
            de_volta = all('igual' in l for l in comparar(lista, manifesto(original)))
            print(f'4. restauração conferida | {de_volta}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
