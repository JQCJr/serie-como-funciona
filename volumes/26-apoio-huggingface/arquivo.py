"""Por dentro de um arquivo safetensors: um cabeçalho em JSON e os números, sem nenhum código.

Uso: python3 arquivo.py header | check | load
"""
import argparse
import json
import math
import struct
from collections import Counter
from pathlib import Path

import comum

BYTES = {'F32': 4, 'F16': 2, 'BF16': 2, 'I64': 8}


def ler_cabecalho(caminho):
    """Os 8 primeiros bytes dizem o tamanho do cabeçalho. O cabeçalho é JSON."""
    with open(caminho, 'rb') as f:
        n = struct.unpack('<Q', f.read(8))[0]        # inteiro sem sinal, 8 bytes, little-endian
        return n, json.loads(f.read(n))


def arquivo_do(modelo):
    return Path(comum.pasta(modelo)) / 'model.safetensors'


def cabecalho():
    for modelo in (comum.VETOR, comum.TEXTO):
        caminho = arquivo_do(modelo)
        n, cab = ler_cabecalho(caminho)
        meta = cab.pop('__metadata__', {})
        tipos = Counter(v['dtype'] for v in cab.values())
        parametros = sum(math.prod(v['shape']) for v in cab.values() if v['dtype'] != 'I64')   # números inteiros não são parâmetros
        print(f'{modelo[0].split("/")[1]}')
        print(f'   arquivo {caminho.stat().st_size} bytes | cabeçalho {n} bytes | {len(cab)} tensores')
        print(f'   tipos {dict(tipos)}')
        print(f'   parâmetros: {parametros} | metadados: {meta}')
        for nome in sorted(cab)[:3]:
            v = cab[nome]
            print(f'   {nome} | {v["dtype"]} | shape {v["shape"]} | bytes {v["data_offsets"][0]} a {v["data_offsets"][1]}')


def confere():
    """O tamanho do arquivo é exatamente 8 + cabeçalho + os bytes de todos os tensores, sem lacuna."""
    caminho = arquivo_do(comum.VETOR)
    n, cab = ler_cabecalho(caminho)
    cab.pop('__metadata__', None)
    faixas = sorted(tuple(v['data_offsets']) for v in cab.values())
    contiguos = all(a[1] == b[0] for a, b in zip(faixas, faixas[1:])) and faixas[0][0] == 0
    dados = sum(BYTES[v['dtype']] * math.prod(v['shape']) for v in cab.values())
    print(f'8 + {n} + {dados} = {8 + n + dados} | tamanho do arquivo: {caminho.stat().st_size}')
    print('as faixas de bytes dos tensores se encostam, sem lacuna nem sobreposição:', contiguos)
    print('o arquivo só tem duas partes: o cabeçalho, que é texto, e os números')


def carrega():
    from safetensors.torch import load_file
    from transformers import AutoModel, AutoTokenizer
    pasta = comum.pasta(comum.VETOR)
    tensores = load_file(Path(pasta) / 'model.safetensors')
    modelo = AutoModel.from_pretrained(pasta)
    estado = modelo.state_dict()
    iguais = sum(1 for k, v in tensores.items() if k in estado and v.equal(estado[k]))
    print(f'load_file: {len(tensores)} tensores | state_dict do modelo: {len(estado)} | iguais: {iguais}')
    so_arquivo = sorted(set(tensores) - set(estado))
    so_modelo = sorted(set(estado) - set(tensores))
    print('só no arquivo:', so_arquivo or 'nenhum', '| só no modelo:', so_modelo or 'nenhum')
    linhas, largura = tensores['embeddings.word_embeddings.weight'].shape
    print(f'embeddings dos tokens: {linhas} linhas de {largura} números | o tokenizer tem '
          f'{len(AutoTokenizer.from_pretrained(pasta))} tokens')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('header', 'check', 'load'))
    opt = cli.parse_args()
    {'header': cabecalho, 'check': confere, 'load': carrega}[opt.modo]()


if __name__ == '__main__':
    main()
