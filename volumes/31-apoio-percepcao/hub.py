"""Os quatro modelos do volume: baixar uma vez, ver o que ficou no cache e conferir que nada pede a internet.

Uso: python3 hub.py download   (uma vez, com internet: cerca de 700 MB)
     python3 hub.py cache      (os arquivos de cada modelo e o tamanho)
     python3 hub.py offline    (carrega os quatro sem rede)
"""
import argparse
import os
from pathlib import Path

import comum


def tamanho(pasta):
    return sum(f.stat().st_size for f in Path(pasta).rglob('*') if f.is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['download', 'cache', 'offline'])
    a = ap.parse_args()
    if a.operacao == 'download':
        for m in comum.MODELOS:
            p = comum.pasta(m, rede=True)
            print(f'{m[0]:34s} {tamanho(p) / 1e6:6.0f} MB')
    elif a.operacao == 'cache':
        total = 0
        print(f'{"modelo":35s} {"weights":36s} {"MB":>4s}')
        for m in comum.MODELOS:
            p = Path(comum.pasta(m))
            arqs = sorted(f.name for f in p.iterdir())
            pesos = sum(f.stat().st_size for f in p.iterdir() if f.suffix == '.safetensors')
            total += tamanho(p)
            print(f'{m[0]:35s} {", ".join(a for a in arqs if a.endswith(".safetensors")):36s} {pesos / 1e6:4.0f}')
        print(f'total no disco: {total / 1e6:.0f} MB')
    else:
        os.environ['HF_HUB_OFFLINE'] = '1'
        torch = comum.preparar_torch()
        from transformers import AutoModelForObjectDetection, UperNetForSemanticSegmentation, WhisperForConditionalGeneration
        classes = {comum.DETECTOR: AutoModelForObjectDetection, comum.SEGMENTADOR: UperNetForSemanticSegmentation,
                   comum.FALA_PEQUENO: WhisperForConditionalGeneration, comum.FALA_MEDIO: WhisperForConditionalGeneration}
        for m in comum.MODELOS:
            modelo = classes[m].from_pretrained(comum.pasta(m))
            n = sum(p.numel() for p in modelo.parameters())
            print(f'{m[0]:34s} {n / 1e6:5.1f} milhões de parâmetros, sem rede')
        del torch


if __name__ == '__main__':
    main()
