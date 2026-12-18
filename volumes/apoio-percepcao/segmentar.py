"""Segmentação semântica com o UperNet: uma classe para cada pixel, e a medida contra as máscaras de uma pessoa.

Uso: python3 segmentar.py labels                    (as classes que o modelo conhece)
     python3 segmentar.py run  [--photo quarto]      (que fração da foto ficou com cada classe)
     python3 segmentar.py eval                       (o IoU dos livros nas seis fotos)
     python3 segmentar.py draw [--photo quarto]      (grava saida/<foto>-segmentacao.png)
"""
import argparse

import comum

LIVRO = 'book'


def carregar():
    comum.preparar_torch()
    from transformers import AutoImageProcessor, UperNetForSemanticSegmentation
    p = comum.pasta(comum.SEGMENTADOR)
    return AutoImageProcessor.from_pretrained(p), UperNetForSemanticSegmentation.from_pretrained(p).eval()


def segmentar(proc, modelo, img):
    """Uma matriz do tamanho da foto, com o número da classe de cada pixel."""
    import torch
    with torch.no_grad():
        saida = modelo(**proc(images=img, return_tensors='pt'))
    return proc.post_process_semantic_segmentation(saida, target_sizes=[(img.height, img.width)])[0].numpy()


def nomes(modelo):
    return {int(k): v.strip() for k, v in modelo.config.id2label.items()}


def labels():
    _, modelo = carregar()
    n = nomes(modelo)
    print(f'classes: {len(n)}, as do ADE20K, um conjunto de fotos de cenas')
    for busca in ['book', 'bookcase', 'shelf', 'cat', 'dog', 'animal', 'person', 'computer', 'blackboard']:
        achou = [f'{k} {v}' for k, v in n.items() if v.split(',')[0] == busca]
        print(f'{busca:10s} -> {achou[0] if achou else "não existe"}')


def run(nome):
    import numpy as np
    import time
    proc, modelo = carregar()
    img, a = comum.foto(nome)
    t = time.time()
    seg = segmentar(proc, modelo, img)
    t = time.time() - t
    n = nomes(modelo)
    conta = np.bincount(seg.ravel(), minlength=len(n))
    print(f'{a["arquivo"]}: {seg.shape[1]} x {seg.shape[0]} pixels, {int((conta > 0).sum())} classes usadas')
    for k in conta.argsort()[::-1][:8]:
        print(f'{n[k]:12s} {100 * conta[k] / seg.size:5.1f}%')
    marcados = sorted({o['categoria'] for o in a['objetos']})
    print('o que a pessoa marcou no COCO: ' + ', '.join(marcados))
    print(f'tempo do modelo nesta foto: {t:.2f} s')


def evaluate():
    import numpy as np
    proc, modelo = carregar()
    k = [i for i, v in nomes(modelo).items() if v == LIVRO][0]
    print('foto          | livro marcado | livro previsto | interseção | IoU')
    soma_i = soma_u = 0
    ious = []
    for a in comum.anotacoes():
        img, _ = comum.foto(a['arquivo'][:-4])
        prev = segmentar(proc, modelo, img) == k
        marc = np.zeros(prev.shape, bool)
        fora = np.zeros(prev.shape, bool)
        for o in a['objetos']:
            if o['categoria'] != LIVRO:
                continue
            m = np.array(comum.mascara(o, img.width, img.height)) > 0
            if o['multidao']:
                fora |= m
            else:
                marc |= m
        fora &= ~marc
        prev &= ~fora                       # pixels numa multidão marcada não contam
        i, u = int((prev & marc).sum()), int((prev | marc).sum())
        soma_i += i
        soma_u += u
        ious.append(i / u)
        print(f'{a["arquivo"][:-4]:13s} | {int(marc.sum()):13d} | {int(prev.sum()):14d} | {i:10d} | {i / u:.2f}')
    print(f'todas, pixels | {"":13s} | {"":14s} | {"":10s} | {soma_i / soma_u:.2f}')
    print(f'média das 6   | {"":13s} | {"":14s} | {"":10s} | {sum(ious) / len(ious):.2f}')


def draw(nome):
    import numpy as np
    from PIL import Image
    proc, modelo = carregar()
    img, a = comum.foto(nome)
    seg = segmentar(proc, modelo, img)
    paleta = np.array([[(37 * k) % 256, (91 * k) % 256, (173 * k) % 256] for k in range(len(nomes(modelo)))], np.uint8)
    cor = Image.fromarray(paleta[seg])
    destino = comum.AQUI / 'saida'
    destino.mkdir(exist_ok=True)
    Image.blend(img, cor, 0.5).save(destino / f'{nome}-segmentacao.png')
    print(f'gravado saida/{nome}-segmentacao.png: cada cor é uma classe')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['labels', 'run', 'eval', 'draw'])
    ap.add_argument('--photo', default='quarto')
    a = ap.parse_args()
    if a.operacao == 'labels':
        labels()
    elif a.operacao == 'run':
        run(a.photo)
    elif a.operacao == 'eval':
        evaluate()
    else:
        draw(a.photo)


if __name__ == '__main__':
    main()
