"""Detecção de objetos com o YOLOS tiny: caixas, rótulos e confiança, e a medida contra as marcas de uma pessoa.

Uso: python3 detectar.py raw   [--photo quarto]                 (o que sai do modelo, antes do limiar)
     python3 detectar.py run   [--photo quarto] [--threshold 0.5]
     python3 detectar.py match [--photo quarto] [--threshold 0.5] (cada caixa de livro contra as anotações)
     python3 detectar.py eval                                   (as seis fotos, cinco limiares)
     python3 detectar.py draw  [--photo quarto] [--threshold 0.5] (grava saida/<foto>-deteccao.png)
"""
import argparse
from collections import Counter

import comum

ALVO = 'book'
LIMIARES = [0.9, 0.7, 0.5, 0.3, 0.1]


def carregar():
    comum.preparar_torch()
    from transformers import AutoImageProcessor, AutoModelForObjectDetection
    p = comum.pasta(comum.DETECTOR)
    return AutoImageProcessor.from_pretrained(p), AutoModelForObjectDetection.from_pretrained(p).eval()


def detectar(proc, modelo, img, limiar):
    """As caixas acima do limiar: (confiança, rótulo, [x, y, largura, altura]), da mais confiante à menos."""
    import torch
    with torch.no_grad():
        saida = modelo(**proc(images=img, return_tensors='pt'))
    r = proc.post_process_object_detection(saida, threshold=limiar, target_sizes=[(img.height, img.width)])[0]
    caixas = []
    for s, l, b in zip(r['scores'].tolist(), r['labels'].tolist(), r['boxes'].tolist()):
        caixas.append((s, modelo.config.id2label[l], [b[0], b[1], b[2] - b[0], b[3] - b[1]]))
    return sorted(caixas, key=lambda c: -c[0])


def casar(caixas, anot):
    """Cada caixa de livro vira acerto, ignorada (dentro de uma multidão marcada) ou falsa."""
    marcados = [o['caixa'] for o in anot['objetos'] if o['categoria'] == ALVO and not o['multidao']]
    multidoes = [o['caixa'] for o in anot['objetos'] if o['categoria'] == ALVO and o['multidao']]
    usados, resultado = set(), []
    for s, l, b in caixas:
        if l != ALVO:
            continue
        livres = [j for j in range(len(marcados)) if j not in usados]
        j = max(livres, key=lambda k: comum.iou(b, marcados[k]), default=None)
        melhor = comum.iou(b, marcados[j]) if j is not None else 0.0
        if melhor >= 0.5:
            usados.add(j)
            resultado.append((s, b, 'acerto', melhor))
        elif any(comum.dentro(b, m) >= 0.5 for m in multidoes):
            resultado.append((s, b, 'ignorada', melhor))
        else:
            resultado.append((s, b, 'falsa', melhor))
    return resultado, len(marcados), len(marcados) - len(usados)


def raw(nome):
    import torch
    proc, modelo = carregar()
    img, _ = comum.foto(nome)
    with torch.no_grad():
        saida = modelo(**proc(images=img, return_tensors='pt'))
    logits = saida.logits[0]
    n, k = logits.shape
    print(f'consultas: {n}; cada uma dá {k} números: {k - 1} classes do COCO e "nenhum objeto"')
    prob = logits.softmax(-1)
    vazio = int((prob.argmax(-1) == k - 1).sum())
    print(f'consultas que escolhem "nenhum objeto": {vazio}; com algum objeto: {n - vazio}')
    melhor = prob[:, :-1].max(-1).values
    for corte in [0.9, 0.5, 0.1]:
        print(f'consultas com alguma classe acima de {corte}: {int((melhor > corte).sum())}')
    print('caixa: 4 números por consulta, centro x, centro y, largura e altura, de 0 a 1')


def run(nome, limiar):
    import time
    proc, modelo = carregar()
    img, a = comum.foto(nome)
    t = time.time()
    caixas = detectar(proc, modelo, img, limiar)
    t = time.time() - t
    print(f'{a["arquivo"]}: {len(caixas)} caixas com confiança de {limiar} ou mais')
    for s, l, b in caixas[:12]:
        print(f'{s:.3f}  {l:12s} x {b[0]:5.0f}  y {b[1]:5.0f}  largura {b[2]:5.0f}  altura {b[3]:5.0f}')
    if len(caixas) > 12:
        print(f'... mais {len(caixas) - 12}')
    print('por rótulo: ' + ', '.join(f'{l} {n}' for l, n in Counter(c[1] for c in caixas).most_common()))
    print(f'tempo do modelo nesta foto: {t:.2f} s')


def match(nome, limiar):
    proc, modelo = carregar()
    img, a = comum.foto(nome)
    res, marcados, perdidos = casar(detectar(proc, modelo, img, limiar), a)
    print(f'{a["arquivo"]}: {marcados} livros marcados um a um; caixas de livro acima de {limiar}: {len(res)}')
    for s, b, tipo, v in res[:10]:
        print(f'{s:.3f}  {tipo:8s}  maior IoU com um livro marcado {v:.2f}')
    if len(res) > 10:
        print(f'... mais {len(res) - 10}')
    print('; '.join(f'{t} {sum(1 for r in res if r[2] == t)}' for t in ['acerto', 'ignorada', 'falsa'])
          + f'; perdidos {perdidos}')


def evaluate():
    proc, modelo = carregar()
    todas = [(a, detectar(proc, modelo, comum.foto(a['arquivo'][:-4])[0], min(LIMIARES))) for a in comum.anotacoes()]
    total = sum(sum(1 for o in a['objetos'] if o['categoria'] == ALVO and not o['multidao']) for a, _ in todas)
    print(f'seis fotos, {total} livros marcados um a um')
    print('limiar | acertos | falsas | ignoradas | perdidos | precisão | recall')
    for limiar in LIMIARES:
        ac = fa = ig = pe = 0
        for a, caixas in todas:
            res, _, perdidos = casar([c for c in caixas if c[0] >= limiar], a)
            ac += sum(1 for r in res if r[2] == 'acerto')
            fa += sum(1 for r in res if r[2] == 'falsa')
            ig += sum(1 for r in res if r[2] == 'ignorada')
            pe += perdidos
        prec = ac / (ac + fa) if ac + fa else 0.0
        print(f'{limiar:6.1f} | {ac:7d} | {fa:6d} | {ig:9d} | {pe:8d} | {prec:8.2f} | {ac / total:6.2f}')


def draw(nome, limiar):
    from PIL import ImageDraw
    proc, modelo = carregar()
    img, a = comum.foto(nome)
    res, _, _ = casar(detectar(proc, modelo, img, limiar), a)
    d = ImageDraw.Draw(img)
    cores = {'acerto': (40, 160, 80), 'ignorada': (120, 120, 120), 'falsa': (220, 60, 40)}
    for o in a['objetos']:
        if o['categoria'] == ALVO and not o['multidao']:
            x, y, w, h = o['caixa']
            d.rectangle([x, y, x + w, y + h], outline=(255, 255, 255), width=1)
    for s, b, tipo, _ in res:
        d.rectangle([b[0], b[1], b[0] + b[2], b[1] + b[3]], outline=cores[tipo], width=3)
    destino = comum.AQUI / 'saida'
    destino.mkdir(exist_ok=True)
    img.save(destino / f'{nome}-deteccao.png')
    print(f'gravado saida/{nome}-deteccao.png: branco, o que a pessoa marcou; verde, acerto; '
          'vermelho, falsa; cinza, ignorada')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['raw', 'run', 'match', 'eval', 'draw'])
    ap.add_argument('--photo', default='quarto')
    ap.add_argument('--threshold', type=float, default=0.5)
    a = ap.parse_args()
    if a.operacao == 'raw':
        raw(a.photo)
    elif a.operacao == 'run':
        run(a.photo, a.threshold)
    elif a.operacao == 'match':
        match(a.photo, a.threshold)
    elif a.operacao == 'eval':
        evaluate()
    else:
        draw(a.photo, a.threshold)


if __name__ == '__main__':
    main()
