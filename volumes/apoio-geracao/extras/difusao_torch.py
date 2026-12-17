"""A difusão da parte IV no PyTorch: os mesmos pontos, os mesmos 50 passos de ruído, a
mesma rede e as mesmas medidas de pontos.py.

Uso: python3 extras/difusao_torch.py same                  (a mesma conta, um exemplo por passo)
     python3 extras/difusao_torch.py batch [--device mps]  (em lotes, oito sementes)
Requer o PyTorch, do volume 23.
"""

import argparse
import math
import random
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import difusao as D  # noqa: E402
from pontos import CENTROS, ESPALHA, amostra_real, cobertos, medir, resumo  # noqa: E402

ITERACOES, SEMENTE = 60000, 7


def suave(z):
    """A ativação de conta.py, z / (1 + |z|), com as mesmas operações."""
    return z / (1 + z.abs())


def same():
    """Os mesmos sorteios de difusao.py, em float64, um ponto por passo, com o autograd
    no lugar de Rede.aprender. A rede treinada gera pelos mesmos sorteios da página do
    generate."""
    sorteio = random.Random(SEMENTE)
    inicio = D.Rede(sorteio)
    w1 = torch.tensor(inicio.w1, dtype=torch.float64, requires_grad=True)
    b1 = torch.zeros(D.OCULTOS, dtype=torch.float64, requires_grad=True)
    w2 = torch.tensor(inicio.w2, dtype=torch.float64, requires_grad=True)
    b2 = torch.zeros(2, dtype=torch.float64, requires_grad=True)
    otim = torch.optim.SGD([w1, b1, w2, b2], lr=D.TAXA)
    t0 = time.perf_counter()
    for i in range(ITERACOES):
        ponto, grupo = amostra_real(sorteio)
        t = sorteio.randint(1, D.T)
        sujo, ruido = D.sujar(ponto, t, sorteio)
        if sorteio.random() < 0.2:
            grupo = None
        otim.param_groups[0]['lr'] = D.TAXA * (1 - 0.9 * i / ITERACOES)
        e = torch.tensor(D.entrada(sujo, t, grupo), dtype=torch.float64)
        y = w2 @ suave(w1 @ e + b1) + b2
        perda = 0.5 * ((y - torch.tensor(ruido, dtype=torch.float64)) ** 2).sum()
        otim.zero_grad()
        perda.backward()
        otim.step()
    seg = time.perf_counter() - t0
    rede = D.Rede(random.Random(0))  # só a forma; os weights vêm do torch
    rede.w1, rede.b1 = w1.tolist(), b1.tolist()
    rede.w2, rede.b2 = w2.tolist(), b2.tolist()
    sorteio = random.Random(SEMENTE + 1000)
    print(f'{ITERACOES} iterações | semente {SEMENTE} | um ponto por passo, no torch')
    print('600 pontos gerados, sem pedir grupo')
    print(resumo([D.gerar(rede, sorteio) for _ in range(600)]))
    t1 = time.perf_counter()
    mao, _ = D.treinar(ITERACOES, SEMENTE)
    seg_mao = time.perf_counter() - t1
    dif = max(abs(a - b) for la, lb in ((rede.w1, mao.w1), (rede.w2, mao.w2))
              for x, y in zip(la, lb) for a, b in zip(x, y))
    print(f'maior diferença entre os weights e os de difusao.py: {dif:.1e}')
    print(f'tempo do treino: torch {seg:.1f} s, difusao.py {seg_mao:.1f} s')


def lote_real(n, gerador, dispositivo):
    """n pontos dos três grupos, sorteados no tensor, como amostra_real."""
    g = torch.randint(len(CENTROS), (n,), generator=gerador, device=dispositivo)
    c = torch.tensor(CENTROS, device=dispositivo)[g]
    return c + ESPALHA * torch.randn(n, 2, generator=gerador, device=dispositivo), g


def entradas(x, t, g):
    """Os oito números de entrada de difusao.py, para um lote: ponto, passo e grupo."""
    f = (t / D.T)[:, None]
    grupo = torch.zeros(len(x), 3, device=x.device)
    tem = g >= 0
    grupo[tem, g[tem]] = 1.0
    return torch.cat([x, f, 4 * f * (1 - f), 1 - 2 * f, grupo], 1)


def treinar_lotes(semente, dispositivo, passos=3000, lote=256):
    gerador = torch.Generator(device=dispositivo).manual_seed(semente)
    torch.manual_seed(semente)
    rede = torch.nn.Sequential(torch.nn.Linear(8, D.OCULTOS), torch.nn.Tanh(),
                               torch.nn.Linear(D.OCULTOS, 2)).to(dispositivo)
    otim = torch.optim.Adam(rede.parameters(), lr=0.003)
    resta = torch.tensor(D.RESTA, device=dispositivo)
    for i in range(passos):
        x0, g = lote_real(lote, gerador, dispositivo)
        t = torch.randint(1, D.T + 1, (lote,), generator=gerador, device=dispositivo)
        ruido = torch.randn(lote, 2, generator=gerador, device=dispositivo)
        r = resta[t - 1][:, None]
        sujo = r.sqrt() * x0 + (1 - r).sqrt() * ruido
        esconde = torch.rand(lote, generator=gerador, device=dispositivo) < 0.2
        g = torch.where(esconde, -1, g)
        for grupo in otim.param_groups:
            grupo['lr'] = 0.003 * (1 - 0.9 * i / passos)
        perda = ((rede(entradas(sujo, t.float(), g)) - ruido) ** 2).sum(1).mean()
        otim.zero_grad()
        perda.backward()
        otim.step()
    return rede, gerador


def gerar_lote(rede, n, gerador, dispositivo):
    """Os 50 passos de volta de difusao.gerar, para n pontos de uma vez."""
    x = torch.randn(n, 2, generator=gerador, device=dispositivo)
    sem = torch.full((n,), -1, device=dispositivo)
    with torch.no_grad():
        for t in range(D.T, 0, -1):
            r = rede(entradas(x, torch.full((n,), float(t), device=dispositivo), sem))
            fator = D.BETA[t - 1] / math.sqrt(1 - D.RESTA[t - 1])
            x = (x - fator * r) / math.sqrt(D.ALFA[t - 1])
            if t > 1:
                x = x + math.sqrt(D.BETA[t - 1]) * torch.randn(
                    n, 2, generator=gerador, device=dispositivo)
    return [tuple(p) for p in x.cpu().tolist()]


def batch(dispositivo):
    print(f'dispositivo: {dispositivo} | 3000 passos de 256 pontos | Adam, taxa 0.003 | '
          f'{D.OCULTOS} unidades, tanh | float32')
    print('semente | plausíveis | fração em cada grupo | grupos cobertos')
    total, t0 = [0, 0, 0, 0], time.perf_counter()
    for s in range(8):
        rede, gerador = treinar_lotes(s, dispositivo)
        plaus, fr = medir(gerar_lote(rede, 600, gerador, dispositivo))
        total[cobertos(fr)] += 1
        print(f'{s} | {plaus:.1%} | ' + ' '.join(f'{f:.0%}' for f in fr) + f' | {cobertos(fr)} de 3')
    print('sementes que cobriram 3, 2, 1 e 0 grupos |', total[3], total[2], total[1], total[0])
    print(f'tempo das oito sementes: {time.perf_counter() - t0:.1f} s')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['same', 'batch'])
    ap.add_argument('--device', default='cpu', choices=['cpu', 'mps'])
    a = ap.parse_args()
    torch.set_num_threads(1)
    same() if a.modo == 'same' else batch(a.device)


if __name__ == '__main__':
    main()
