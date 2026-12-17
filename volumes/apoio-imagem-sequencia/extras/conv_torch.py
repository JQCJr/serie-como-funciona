"""A convolução com o PyTorch: o mesmo filtro, a mesma rede e uma tarefa maior.

Uso: python3 extras/conv_torch.py same | train | shapes | scale [--device cpu|mps]
     [--images N] [--epochs N] [--batch N]
Pede o PyTorch: python3 -m pip install torch.
"""
import argparse
import math
import random
import time

import sys
from pathlib import Path

import torch
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from convolucao import VERTICAL, convolver  # noqa: E402
from dispositivo import escolher, esperar  # noqa: E402
from imagens import CLASSES, conjunto, figura  # noqa: E402

FILTROS, TAXA = 4, 0.05


def mesmo_filtro():
    img = figura('vertical', 2, 3)
    mao = convolver(img, VERTICAL)
    x = torch.tensor(img).reshape(1, 1, 8, 8)            # (imagens, canais, linhas, colunas)
    w = torch.tensor(VERTICAL, dtype=torch.float32).reshape(1, 1, 3, 3)
    mapa = torch.nn.functional.conv2d(x, w)
    print('entrada', tuple(x.shape), '| filtro', tuple(w.shape), '| mapa', tuple(mapa.shape))
    for linha in mapa[0, 0].tolist():
        print('   ', ' '.join(f'{v:2.0f}' for v in linha))
    dif = max(abs(a - b) for la, lb in zip(mao, mapa[0, 0].tolist()) for a, b in zip(la, lb))
    print('maior diferença em relação a convolucao.py:', dif)
    camada = nn.Conv2d(1, 16, 3, padding=1)
    print('nn.Conv2d(1, 16, 3, padding=1): weight', tuple(camada.weight.shape), '| bias', tuple(camada.bias.shape))
    print('a mesma layer aplicada à imagem 8 × 8:', tuple(camada(x).shape))


class Convolucional(nn.Module):
    """A rede do volume 24: 4 filtros 3 × 3, ReLU, o maior valor de cada mapa, 3 logits."""

    def __init__(self):
        super().__init__()
        self.conv = nn.Conv2d(1, FILTROS, 3)
        self.saida = nn.Linear(FILTROS, len(CLASSES))

    def forward(self, x):
        mapas = torch.relu(self.conv(x))
        maiores = mapas.amax(dim=(2, 3))
        return self.saida(maiores)


def treina_volume():
    """Os mesmos weights iniciais, a mesma ordem dos exemplos e a mesma taxa do volume 24."""
    sorteio = random.Random(7)
    w = [[[sorteio.uniform(-0.5, 0.5) for _ in range(3)] for _ in range(3)] for _ in range(FILTROS)]
    v = [[sorteio.uniform(-0.5, 0.5) for _ in range(FILTROS)] for _ in CLASSES]
    for _ in range(16 * 64 + 3 * 16):                     # os números que o volume sorteia para a rede densa
        sorteio.random()
    rede = Convolucional().double()
    with torch.no_grad():
        rede.conv.weight.copy_(torch.tensor(w, dtype=torch.float64).reshape(FILTROS, 1, 3, 3))
        rede.conv.bias.zero_()
        rede.saida.weight.copy_(torch.tensor(v, dtype=torch.float64))
        rede.saida.bias.zero_()
    treino, teste = conjunto(300, 1), conjunto(200, 2)
    otimizador = torch.optim.SGD(rede.parameters(), lr=TAXA)
    perda = nn.CrossEntropyLoss()
    imagem = lambda img: torch.tensor(img, dtype=torch.float64).reshape(1, 1, 8, 8)
    perdas = []
    t0 = time.perf_counter()
    for _ in range(20):
        ordem = treino[:]
        sorteio.shuffle(ordem)
        soma = 0.0
        for img, classe in ordem:                        # um exemplo por passo, como no volume
            otimizador.zero_grad()
            custo = perda(rede(imagem(img)), torch.tensor([classe]))
            custo.backward()
            otimizador.step()
            soma += custo.item()
        perdas.append(soma / len(ordem))
    segundos = time.perf_counter() - t0
    with torch.no_grad():
        acerto = lambda pares: sum(rede(imagem(i)).argmax().item() == c for i, c in pares) / len(pares)
        print('treino: 300 imagens | teste: 200 | 20 epochs | um exemplo por passo, SGD com taxa 0.05')
        print('rede | weights | loss na epoch 1 | loss na última | acerto no treino | acerto no teste')
        print(f'convolucional | {sum(p.numel() for p in rede.parameters())} | {perdas[0]:.6f} | {perdas[-1]:.6f}'
              f' | {acerto(treino):.1%} | {acerto(teste):.1%}')
    print(f'tempo do treino: {segundos:.2f} s para {20 * len(treino)} passos, {segundos / (20 * len(treino)) * 1e6:.0f} µs por passo')


def tracos(n, lado, semente):
    """n imagens lado × lado com um traço de 5 pontos (vertical, horizontal ou diagonal) e 2% de ruído."""
    g = torch.Generator().manual_seed(semente)
    classes = torch.randint(0, 3, (n,), generator=g)
    x = (torch.rand(n, 1, lado, lado, generator=g) < 0.02).float()
    inicio = torch.randint(0, lado - 4, (n, 2), generator=g)
    passos = torch.tensor([[1, 0], [0, 1], [1, 1]])
    k = torch.arange(5)
    linhas = inicio[:, :1] + k * passos[classes][:, :1]
    colunas = inicio[:, 1:] + k * passos[classes][:, 1:]
    x[torch.arange(n)[:, None], 0, linhas, colunas] = 1.0
    return x, classes


def rede_maior():
    return nn.Sequential(
        nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Linear(32 * 8 * 8, 3))


def formas():
    x = torch.zeros(64, 1, 32, 32)
    print('entrada', tuple(x.shape))
    for camada in rede_maior():
        x = camada(x)
        print(f'{type(camada).__name__:10s} -> {tuple(x.shape)}')


def escala(dispositivo, n, epocas, lote):
    x, y = tracos(n, 32, 1)
    xt, yt = tracos(2000, 32, 2)
    x, y, xt, yt = x.to(dispositivo), y.to(dispositivo), xt.to(dispositivo), yt.to(dispositivo)
    torch.manual_seed(7)
    rede = rede_maior().to(dispositivo)
    otimizador = torch.optim.Adam(rede.parameters(), lr=1e-3)
    perda = nn.CrossEntropyLoss()
    ordem_g = torch.Generator().manual_seed(7)
    print(f'{n} imagens 32 × 32 | {sum(p.numel() for p in rede.parameters())} parâmetros | '
          f'batch {lote} | dispositivo {dispositivo}')
    for epoca in range(1, epocas + 1):
        esperar(dispositivo)
        t0 = time.perf_counter()
        ordem = torch.randperm(n, generator=ordem_g).to(dispositivo)
        for i in range(0, n, lote):
            idx = ordem[i:i + lote]
            otimizador.zero_grad()
            perda(rede(x[idx]), y[idx]).backward()
            otimizador.step()
        esperar(dispositivo)
        seg = time.perf_counter() - t0
        with torch.no_grad():
            acerto = (rede(xt).argmax(dim=1) == yt).float().mean().item()
        print(f'epoch {epoca} | {seg:.2f} s | {n / seg:.0f} imagens por segundo | acerto no teste {acerto:.1%}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('same', 'train', 'shapes', 'scale'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'))
    cli.add_argument('--images', dest='n', type=int, default=20000)
    cli.add_argument('--epochs', dest='epocas', type=int, default=2)
    cli.add_argument('--batch', dest='lote', type=int, default=64)
    opt = cli.parse_args()
    if opt.modo == 'same':
        mesmo_filtro()
    elif opt.modo == 'train':
        treina_volume()
    elif opt.modo == 'shapes':
        formas()
    else:
        escala(escolher(opt.dispositivo), opt.n, opt.epocas, opt.lote)


if __name__ == '__main__':
    main()
