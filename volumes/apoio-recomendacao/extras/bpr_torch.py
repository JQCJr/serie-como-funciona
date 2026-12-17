"""O BPR da parte V no PyTorch, com os mesmos dados, a mesma divisão e as mesmas
medidas de comum.py.

Uso: python3 extras/bpr_torch.py same                  (a mesma conta, compra a compra)
     python3 extras/bpr_torch.py batch [--device mps]  (em lotes, como num projeto)
     python3 extras/bpr_torch.py seeds                 (os dois, com cinco sementes)
Requer o PyTorch, do volume 23, e os dados de gerar.py.
"""

import argparse
import random
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bpr  # noqa: E402
from comum import dividir, linha, medir, titulos, vistos  # noqa: E402

K, EPOCAS, TAXA, REG = 16, 30, 0.05, 0.01
MOSTRAR = (1, 5, 10, 20, 30)


def recomendador(P, Q, usuarios, tits):
    """A mesma função recomendar de bpr.py, lendo os vetores dos tensores."""
    pos = {u: n for n, u in enumerate(usuarios)}

    def recomendar(u, comprados, n):
        if u not in pos:
            return []
        with torch.no_grad():
            nota = (Q @ P[pos[u]]).tolist()
        cand = [(t, x) for t, x in zip(tits, nota) if t not in comprados]
        return [t for t, _ in sorted(cand, key=lambda c: (-c[1], c[0]))[:n]]

    return recomendar


def same():
    """Os mesmos sorteios de bpr.py, em float64, um par por passo, com o gradiente do
    autograd no lugar das três linhas de atualização."""
    treino, validacao, teste = dividir()
    tits = sorted(titulos())
    ja = vistos(treino)
    usuarios = sorted(ja)
    sorteio = random.Random(bpr.SEMENTE)
    p0 = [[sorteio.gauss(0, 0.1) for _ in range(K)] for _ in usuarios]
    q0 = [[sorteio.gauss(0, 0.1) for _ in range(K)] for _ in tits]
    P = torch.tensor(p0, dtype=torch.float64, requires_grad=True)
    Q = torch.tensor(q0, dtype=torch.float64, requires_grad=True)
    iu = {u: n for n, u in enumerate(usuarios)}
    it = {t: n for n, t in enumerate(tits)}
    pares = sorted({(c['cliente'], c['titulo']) for c in treino})
    otim = torch.optim.SGD([P, Q], lr=TAXA)
    recomendar = recomendador(P, Q, usuarios, tits)
    print('época | recall@10 na validação | NDCG@10 na validação')
    t0 = time.perf_counter()
    for e in range(1, EPOCAS + 1):
        sorteio.shuffle(pares)
        for u, i in pares:
            j = sorteio.choice(tits)
            while j in ja[u]:
                j = sorteio.choice(tits)
            pu, qi, qj = P[iu[u]], Q[it[i]], Q[it[j]]
            perda = -F.logsigmoid(pu @ (qi - qj)) + REG / 2 * (
                pu @ pu + qi @ qi + qj @ qj)
            otim.zero_grad()
            perda.backward()
            otim.step()
        if e in MOSTRAR:
            r, n, _ = medir(recomendar, validacao, treino)
            print(f'{e} | {r:.3f} | {n:.3f}')
    seg = time.perf_counter() - t0
    print('modelo | recall@10 | NDCG@10 | cobertura do catálogo')
    linha('BPR no torch, teste', medir(recomendar, teste, treino), len(tits))
    _, q = bpr.treinar(treino, validacao, mostrar=False)
    dif = max(abs(Q[it[t]][f].item() - q[t][f]) for t in tits for f in range(K))
    print(f'maior diferença entre os vetores dos títulos e os de bpr.py: {dif:.1e}')
    print(f'{len(pares) * EPOCAS} passos, um par por passo | tempo: {seg:.1f} s')


def batch(dispositivo, semente=bpr.SEMENTE, mostrar=True):
    """Lotes de 256 compras, títulos não comprados sorteados no próprio tensor, Adam e
    float32: o formato de um projeto, que roda igual na CPU e na GPU."""
    treino, validacao, teste = dividir()
    tits = sorted(titulos())
    ja = vistos(treino)
    usuarios = sorted(ja)
    iu = {u: n for n, u in enumerate(usuarios)}
    it = {t: n for n, t in enumerate(tits)}
    pares = sorted({(c['cliente'], c['titulo']) for c in treino})
    U = torch.tensor([iu[u] for u, _ in pares], device=dispositivo)
    I = torch.tensor([it[i] for _, i in pares], device=dispositivo)
    comprado = torch.zeros(len(usuarios), len(tits), dtype=torch.bool)
    for u, ts in ja.items():
        comprado[iu[u], [it[t] for t in ts]] = True
    comprado = comprado.to(dispositivo)
    torch.manual_seed(semente)
    P = torch.nn.Embedding(len(usuarios), K).to(dispositivo)
    Q = torch.nn.Embedding(len(tits), K).to(dispositivo)
    for emb in (P, Q):
        torch.nn.init.normal_(emb.weight, std=0.1)
    otim = torch.optim.Adam([*P.parameters(), *Q.parameters()], lr=0.01)
    gerador = torch.Generator(device=dispositivo).manual_seed(semente)
    if mostrar:
        print(f'dispositivo: {dispositivo} | lotes de 256 | Adam, taxa 0.01 | float32')
        print('época | recall@10 na validação | NDCG@10 na validação')
    recomendar = recomendador(P.weight, Q.weight, usuarios, tits)
    t0 = time.perf_counter()
    for e in range(1, EPOCAS + 1):
        ordem = torch.randperm(len(pares), generator=gerador, device=dispositivo)
        for ini in range(0, len(pares), 256):
            b = ordem[ini:ini + 256]
            u, i = U[b], I[b]
            j = torch.randint(len(tits), (len(b),), generator=gerador, device=dispositivo)
            ruins = comprado[u, j]
            while ruins.any():  # sorteia de novo onde caiu num título já comprado
                j[ruins] = torch.randint(len(tits), (int(ruins.sum()),),
                                         generator=gerador, device=dispositivo)
                ruins = comprado[u, j]
            pu, qi, qj = P(u), Q(i), Q(j)
            x = (pu * (qi - qj)).sum(1)
            perda = -F.logsigmoid(x).mean() + REG / 2 * (
                pu.pow(2).sum(1) + qi.pow(2).sum(1) + qj.pow(2).sum(1)).mean()
            otim.zero_grad()
            perda.backward()
            otim.step()
        if mostrar and e in MOSTRAR:
            r, n, _ = medir(recomendar, validacao, treino)
            print(f'{e} | {r:.3f} | {n:.3f}')
    if not mostrar:
        return medir(recomendar, teste, treino)
    if dispositivo == 'mps':
        torch.mps.synchronize()
    seg = time.perf_counter() - t0
    print('modelo | recall@10 | NDCG@10 | cobertura do catálogo')
    linha('BPR em lotes, teste', medir(recomendar, teste, treino), len(tits))
    passos = EPOCAS * -(-len(pares) // 256)
    print(f'{passos} passos, 256 pares por passo | tempo: {seg:.1f} s')


def seeds():
    """O mesmo modelo muda com a semente: a ordem das compras e os títulos sorteados."""
    treino, validacao, teste = dividir()
    print(f'recall@10 no teste, {len(teste)} clientes')
    print('semente | bpr.py, compra a compra | torch, em lotes')
    for s in range(1, 6):
        bpr.SEMENTE = s
        rec, _ = bpr.treinar(treino, validacao, mostrar=False)
        a = medir(rec, teste, treino)[0]
        b = batch('cpu', s, mostrar=False)[0]
        print(f'{s} | {a:.3f} | {b:.3f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['same', 'batch', 'seeds'])
    ap.add_argument('--device', default='cpu', choices=['cpu', 'mps'])
    a = ap.parse_args()
    torch.set_num_threads(1)
    {'same': same, 'seeds': seeds}.get(a.modo, lambda: batch(a.device))()


if __name__ == '__main__':
    main()
