"""O experimento 11, os dígitos de 5 x 7 pontos, no PyTorch: as mesmas imagens, a
mesma rede de 32 unidades ocultas e as mesmas medidas de lab_digitos.py.

Uso: python3 extras/digitos_torch.py same                  (a mesma conta, um exemplo por passo)
     python3 extras/digitos_torch.py batch [--device mps]  (em lotes, como num projeto)
Requer: python3 -m pip install torch
"""

import argparse
import random
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import lab_digitos as L  # noqa: E402

OCULTA, EPOCAS, TAXA = 32, 15, 0.05


def dados(dispositivo='cpu', tipo=torch.float64):
    Xt, yt = L.amostras(2000, 1)
    Xs, ys = L.amostras(500, 2)
    t = lambda X: torch.tensor(X, dtype=tipo, device=dispositivo)  # noqa: E731
    r = lambda y: torch.tensor(y, device=dispositivo)  # noqa: E731
    return (Xt, yt), (t(Xt), r(yt)), (t(Xs), r(ys))


def medir(rede, X, y):
    with torch.no_grad():
        z, y = rede(X).cpu(), y.cpu()   # a GPU do Mac não tem float64: a medida é na CPU
        acerto = (z.argmax(1) == y).double().mean().item()
        perda = torch.nn.functional.cross_entropy(z.double(), y).item()
    return acerto, perda


def rede_vazia(tipo=torch.float64):
    return torch.nn.Sequential(torch.nn.Linear(35, OCULTA), torch.nn.ReLU(),
                               torch.nn.Linear(OCULTA, 10)).to(tipo)


def same():
    """Os weights iniciais de criar, a ordem de treinar e um exemplo por passo, em
    float64. A perda e o autograd substituem a volta escrita à mão."""
    (Xl, yl), (Xt, yt), (Xs, ys) = dados()
    inicio = L.criar(35, OCULTA, 10, 7)
    rede = rede_vazia()
    with torch.no_grad():
        for camada, (W, b) in zip((rede[0], rede[2]), inicio):
            camada.weight.copy_(torch.tensor(W, dtype=torch.float64))
            camada.bias.copy_(torch.tensor(b, dtype=torch.float64))
    otim = torch.optim.SGD(rede.parameters(), lr=TAXA)
    ordem = list(range(len(Xl)))
    sorteio = random.Random(3)
    t0 = time.perf_counter()
    for _ in range(EPOCAS):
        sorteio.shuffle(ordem)
        for i in ordem:
            perda = torch.nn.functional.cross_entropy(rede(Xt[i:i + 1]), yt[i:i + 1])
            otim.zero_grad()
            perda.backward()
            otim.step()
    seg = time.perf_counter() - t0
    t1 = time.perf_counter()
    mao = L.treinar(L.criar(35, OCULTA, 10, 7), Xl, yl, epocas=EPOCAS, taxa=TAXA, semente=3)
    seg_mao = time.perf_counter() - t1
    print('rede | weights | acerto no treino | acerto no teste | loss no teste')
    at, _ = medir(rede, Xt, yt)
    ac, pe = medir(rede, Xs, ys)
    n = sum(p.numel() for p in rede.parameters())
    print(f'32 unidades, torch | {n} | {at:.3f} | {ac:.3f} | {pe:.3f}')
    dif = max(abs(a - b) for camada, (W, b0) in zip((rede[0], rede[2]), mao)
              for a, b in zip(camada.weight.flatten().tolist(), [v for lin in W for v in lin]))
    print(f'maior diferença entre os weights e os de lab_digitos.py: {dif:.1e}')
    print(f'{EPOCAS * len(Xl)} passos, um exemplo por passo | tempo: torch {seg:.1f} s, '
          f'lab_digitos.py {seg_mao:.1f} s')


def batch(dispositivo):
    """Lotes de 64, Adam, float32 e o começo padrão das layers do torch. Uma validação
    nova, de 500 imagens, escolhe a época; o teste só é medido no fim."""
    torch.manual_seed(7)
    _, (Xt, yt), (Xs, ys) = dados(dispositivo, torch.float32)
    Xv, yv = L.amostras(500, 4)
    Xv = torch.tensor(Xv, dtype=torch.float32, device=dispositivo)
    yv = torch.tensor(yv, device=dispositivo)
    rede = rede_vazia(torch.float32).to(dispositivo)
    otim = torch.optim.Adam(rede.parameters(), lr=0.01)
    gerador = torch.Generator(device=dispositivo).manual_seed(3)
    print(f'dispositivo: {dispositivo} | lotes de 64 | Adam, taxa 0.01 | float32')
    print('época | acerto no treino | acerto na validação')
    melhor, guardada = (-1, 0), None
    t0 = time.perf_counter()
    for e in range(1, 4 * EPOCAS + 1):
        ordem = torch.randperm(len(Xt), generator=gerador, device=dispositivo)
        for ini in range(0, len(Xt), 64):
            b = ordem[ini:ini + 64]
            perda = torch.nn.functional.cross_entropy(rede(Xt[b]), yt[b])
            otim.zero_grad()
            perda.backward()
            otim.step()
        av, _ = medir(rede, Xv, yv)
        if av > melhor[0]:
            melhor = (av, e)
            guardada = {k: v.clone() for k, v in rede.state_dict().items()}
        if e % EPOCAS == 0:
            print(f'{e} | {medir(rede, Xt, yt)[0]:.3f} | {av:.3f}')
    if dispositivo == 'mps':
        torch.mps.synchronize()
    seg = time.perf_counter() - t0
    rede.load_state_dict(guardada)
    ac, pe = medir(rede, Xs, ys)
    print(f'guardada a época {melhor[1]}, com {melhor[0]:.3f} na validação')
    print(f'teste: acerto {ac:.3f} | loss {pe:.3f}')
    print(f'{4 * EPOCAS * -(-len(Xt) // 64)} passos, 64 imagens por passo | tempo: {seg:.1f} s')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['same', 'batch'])
    ap.add_argument('--device', default='cpu', choices=['cpu', 'mps'])
    a = ap.parse_args()
    torch.set_num_threads(1)
    same() if a.modo == 'same' else batch(a.device)


if __name__ == '__main__':
    main()
