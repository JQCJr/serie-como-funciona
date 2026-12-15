"""Resumos criptográficos: a impressão digital de um texto ou de um arquivo.

Uso: python3 resumo.py texto | avalanche | colisao | manifesto | conferir
"""

import hashlib
import shutil
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
DOCS = BASE / 'documentos'


def sha256(dados):
    """Resumo SHA-256 de um texto ou de bytes, em hexadecimal."""
    if isinstance(dados, str):
        dados = dados.encode('utf-8')
    return hashlib.sha256(dados).hexdigest()


def bits_diferentes(hex_a, hex_b):
    """Quantos dos 256 bits mudam entre dois resumos."""
    return bin(int(hex_a, 16) ^ int(hex_b, 16)).count('1')


def resumo_curto(texto, bits):
    """Só os primeiros bits do SHA-256: um resumo fraco de propósito."""
    return int(sha256(texto), 16) >> (256 - bits)


def primeira_colisao(bits):
    """Gera textos em sequência até dois terem o mesmo resumo curto."""
    vistos = {}
    n = 0
    while True:
        texto = f'pedido {n}'
        r = resumo_curto(texto, bits)
        if r in vistos:
            return n + 1, vistos[r], texto
        vistos[r] = texto
        n += 1


def manifesto(pasta):
    """Um resumo por arquivo, em ordem de nome."""
    return {p.name: sha256(p.read_bytes()) for p in sorted(pasta.iterdir()) if p.is_file()}


def comparar(antes, depois):
    """Lista o que mudou, sumiu ou apareceu entre dois manifestos."""
    linhas = []
    for nome in sorted(set(antes) | set(depois)):
        if nome not in depois:
            linhas.append(f'{nome} | sumiu')
        elif nome not in antes:
            linhas.append(f'{nome} | novo')
        elif antes[nome] != depois[nome]:
            linhas.append(f'{nome} | alterado')
        else:
            linhas.append(f'{nome} | igual')
    return linhas


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'text'
    if modo == 'text':
        for t in ('feira', 'Feira', 'feira de livros', ''):
            print(f'{t!r:18} | {len(t.encode("utf-8")):2d} bytes | {sha256(t)}')
    elif modo == 'avalanche':
        a = 'A multa por dia de atraso é de 2 reais.'
        b = 'A multa por dia de atraso é de 3 reais.'
        ra, rb = sha256(a), sha256(b)
        print(a, '|', ra[:16] + '…')
        print(b, '|', rb[:16] + '…')
        print(f'bits diferentes | {bits_diferentes(ra, rb)} de 256')
        difs = [bits_diferentes(sha256(f'pedido {n}'), sha256(f'pedido {n + 1}'))
                for n in range(1000)]
        print(f'em 1000 pares de textos vizinhos | mínimo {min(difs)} | '
              f'média {sum(difs) / len(difs):.1f} | máximo {max(difs)}')
    elif modo == 'collision':
        print('bits do resumo | valores possíveis | textos até a primeira colisão')
        for bits in (8, 16, 24, 32):
            n, t1, t2 = primeira_colisao(bits)
            print(f'{bits} | {2 ** bits} | {n} | {t1!r} e {t2!r}')
    elif modo == 'manifest':
        for nome, r in manifesto(DOCS).items():
            print(f'{r}  {nome}')
    elif modo == 'check':
        antes = manifesto(DOCS)
        with tempfile.TemporaryDirectory() as tmp:
            copia = Path(tmp) / 'documentos'
            shutil.copytree(DOCS, copia)
            contrato = copia / 'contrato.txt'
            contrato.write_text(
                contrato.read_text(encoding='utf-8').replace('2 reais', '20 reais'),
                encoding='utf-8',
            )
            (copia / 'aviso.txt').unlink()
            (copia / 'nota.txt').write_text('arquivo que não estava na lista\n')
            for linha in comparar(antes, manifesto(copia)):
                print(linha)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
