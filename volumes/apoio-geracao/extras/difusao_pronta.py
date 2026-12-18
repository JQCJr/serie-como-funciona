"""Uma difusão pronta: o modelo do artigo de 2020, treinado em imagens 32 x 32.

Uso: python3 extras/difusao_pronta.py [--device cpu|mps] [--images 4]
Pede o torch e o diffusers: python3 -m pip install torch diffusers
Na primeira vez, baixa o modelo google/ddpm-cifar10-32, cerca de 140 MB.
Grava difusao.png: cada linha é uma imagem, do ruído puro, à esquerda, até o fim.
"""
import argparse
import time

import torch
from diffusers import DDIMScheduler, UNet2DModel
from PIL import Image

MODELO = 'google/ddpm-cifar10-32'
PASSOS = 50                  # os mesmos 50 passos do laboratório do volume
MOSTRAR = (0, 10, 25, 40, 50)  # depois de quantos passos guardar a imagem



def esperar(dispositivo):
    """Espera a GPU terminar o que já recebeu, para o relógio medir o trabalho, e não só o envio."""
    if dispositivo == 'mps':
        torch.mps.synchronize()
    elif dispositivo == 'cuda':
        torch.cuda.synchronize()

def para_imagem(x):
    """De um tensor (3, 32, 32) entre -1 e 1 para uma imagem RGB."""
    x = ((x.clamp(-1, 1) + 1) * 127.5).round().to(torch.uint8)
    return Image.fromarray(x.permute(1, 2, 0).cpu().numpy())


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    padrao = 'mps' if torch.backends.mps.is_available() else 'cpu'
    cli.add_argument('--device', default=padrao)
    cli.add_argument('--images', type=int, default=4)
    opt = cli.parse_args()
    unet = UNet2DModel.from_pretrained(MODELO).to(opt.device).eval()
    agenda = DDIMScheduler.from_pretrained(MODELO)
    agenda.set_timesteps(PASSOS)
    print(f'{MODELO} | {sum(p.numel() for p in unet.parameters())} parâmetros | '
          f'dispositivo {opt.device}')
    gerador = torch.Generator().manual_seed(7)
    x = torch.randn((opt.images, 3, 32, 32), generator=gerador).to(opt.device)
    quadros = {0: x.clone()}
    esperar(opt.device)  # a GPU trabalha em paralelo: o relógio só vale depois de esperar por ela
    t0 = time.perf_counter()
    with torch.no_grad():
        for k, t in enumerate(agenda.timesteps, 1):
            ruido = unet(x, t).sample          # a rede estima o ruído da imagem
            x = agenda.step(ruido, t, x).prev_sample  # e tira uma parte dele
            if k in MOSTRAR:
                quadros[k] = x.clone()
    esperar(opt.device)
    segundos = time.perf_counter() - t0
    print(f'{PASSOS} passos | {opt.images} imagens | {segundos:.1f} s')
    grade = Image.new('RGB', (34 * len(MOSTRAR), 34 * opt.images), 'white')
    for c, k in enumerate(MOSTRAR):
        for r in range(opt.images):
            grade.paste(para_imagem(quadros[k][r]), (34 * c + 1, 34 * r + 1))
    grade.save('difusao.png')
    colunas = ', '.join(map(str, MOSTRAR))
    print(f'difusao.png | colunas: depois de {colunas} passos')


if __name__ == '__main__':
    main()
