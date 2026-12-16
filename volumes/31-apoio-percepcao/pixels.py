"""Uma foto vista como números, antes e depois do preparo que cada modelo pede.

Uso: python3 pixels.py show [--photo quarto]    (tamanho, canais e alguns pixels)
     python3 pixels.py prep [--photo quarto]    (o que o detector e o segmentador recebem)
"""
import argparse

import comum


def show(nome):
    img, a = comum.foto(nome)
    lg, at = img.size
    print(f'foto {a["arquivo"]}: {lg} x {at} pixels, 3 canais (vermelho, verde, azul)')
    print(f'números na foto: {lg} x {at} x 3 = {lg * at * 3:,}'.replace(',', '.'))
    print('pixel (x, y)   R    G    B')
    for x, y in [(0, 0), (lg // 2, at // 2), (lg - 1, at - 1)]:
        r, g, b = img.getpixel((x, y))
        print(f'({x:3d}, {y:3d})   {r:3d}  {g:3d}  {b:3d}')
    h = img.convert('L').histogram()
    acum, mediana = 0, 0
    for v, n in enumerate(h):
        acum += n
        if acum >= (lg * at + 1) // 2:
            mediana = v
            break
    usados = [v for v, n in enumerate(h) if n]
    print(f'brilho: mínimo {usados[0]}, mediana {mediana}, máximo {usados[-1]}, de 0 a 255')


def prep(nome):
    comum.preparar_torch()
    from transformers import AutoImageProcessor
    img, a = comum.foto(nome)
    print(f'foto {a["arquivo"]}: {img.size[0]} x {img.size[1]}')
    for rotulo, m in [('detector', comum.DETECTOR), ('segmentador', comum.SEGMENTADOR)]:
        p = AutoImageProcessor.from_pretrained(comum.pasta(m))
        t = p(images=img, return_tensors='pt')['pixel_values']
        media = ', '.join(f'{v:.3f}' for v in p.image_mean)
        desvio = ', '.join(f'{v:.3f}' for v in p.image_std)
        print(f'{rotulo}: tensor {tuple(t.shape)}, valores de {t.min().item():.2f} a {t.max().item():.2f}')
        print(f'   média subtraída ({media}); dividido por ({desvio})')
        r, g, b = img.getpixel((img.size[0] // 2, img.size[1] // 2))
        nr = (r / 255 - p.image_mean[0]) / p.image_std[0]
        print(f'   o vermelho {r} do centro vira ({r} / 255 - {p.image_mean[0]:.3f}) / {p.image_std[0]:.3f} = {nr:.3f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['show', 'prep'])
    ap.add_argument('--photo', default='quarto')
    a = ap.parse_args()
    {'show': show, 'prep': prep}[a.operacao](a.photo)


if __name__ == '__main__':
    main()
