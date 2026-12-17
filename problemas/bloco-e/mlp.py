"""Solução do problema aberto do bloco E: uma rede em PyTorch contra a árvore do volume 19.
Usa os dados e o preparo do apoio-ml (volume 19) e o PyTorch do volume 23, só na CPU.
Uso: python3 mlp.py   (procura ../../volumes/19-apoio-ml; ou python3 mlp.py CAMINHO-DO-APOIO-ML)"""
import sys
from pathlib import Path
from statistics import mean, pstdev

import torch
from torch import nn

APOIO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'volumes' / '19-apoio-ml'
sys.path.insert(0, str(APOIO))
from base import dividir, ler, mae, montar  # noqa: E402
from arvore import crescer, prever  # noqa: E402

torch.set_default_dtype(torch.float64)   # float64 na CPU: os números se repetem de uma máquina para outra
torch.set_num_threads(1)
EPOCHS = 1500
PACIENCIA = 200


def rede(largura, ocultas):
    camadas, entrada = [], 6
    for _ in range(ocultas):
        camadas += [nn.Linear(entrada, largura), nn.ReLU()]
        entrada = largura
    return nn.Sequential(*camadas, nn.Linear(entrada, 1))


def treinar(Xt, yt, Xv=None, yv=None, largura=16, ocultas=1, loss='L1', decay=0.0, semente=0, epochs=EPOCHS):
    """Full batch com Adam. Com validação, guarda a epoch de menor MAE e para depois de PACIENCIA sem melhora."""
    torch.manual_seed(semente)
    modelo = rede(largura, ocultas)
    opt = torch.optim.Adam(modelo.parameters(), lr=0.01, weight_decay=decay)
    perda = nn.L1Loss() if loss == 'L1' else nn.MSELoss()
    X, y = torch.tensor(Xt), torch.tensor(yt, dtype=torch.float64).unsqueeze(1)
    melhor, melhor_epoch, estado = float('inf'), epochs, None
    for epoch in range(1, epochs + 1):
        opt.zero_grad()
        perda(modelo(X), y).backward()
        opt.step()
        if Xv is not None:
            m = medir(modelo, Xv, yv)
            if m < melhor:
                melhor, melhor_epoch = m, epoch
                estado = {k: v.clone() for k, v in modelo.state_dict().items()}
            elif epoch - melhor_epoch >= PACIENCIA:
                break
    if estado:
        modelo.load_state_dict(estado)
    return modelo, melhor, melhor_epoch


def medir(modelo, X, y):
    with torch.no_grad():
        return mae(modelo(torch.tensor(X)).squeeze(1).tolist(), y)


def main():
    partes = dividir(ler())
    (Xt, yt), (Xv, yv), (Xte, yte) = montar(partes['treino'], [partes['validacao'], partes['teste']])
    print(f'linhas | treino {len(yt)} | validação {len(yv)} | teste {len(yte)}')

    print('\n1. Escolha na validação (semente 0, Adam, taxa 0,01, full batch)')
    print('loss | layers ocultas | largura | weight decay | melhor epoch | MAE na validação')
    grade = []
    for loss in ('MSE', 'L1'):
        for ocultas in (1, 2):
            for largura in (4, 16, 64):
                for decay in (0.0, 0.01):
                    _, m, ep = treinar(Xt, yt, Xv, yv, largura, ocultas, loss, decay)
                    grade.append((m, loss, ocultas, largura, decay, ep))
                    print(f'{loss} | {ocultas} | {largura} | {decay:g} | {ep} | {m:.4f}')
    m, loss, ocultas, largura, decay, ep = min(grade)
    desc = f"{loss}, {ocultas} layer{'s' if ocultas > 1 else ''} oculta{'s' if ocultas > 1 else ''} de {largura}, decay {decay:g}"
    print(f'escolhida | {desc}, {ep} epochs | {m:.4f}')

    print('\n2. A mesma escolha com cinco sementes')
    medidas = [treinar(Xt, yt, Xv, yv, largura, ocultas, loss, decay, semente=s) for s in range(5)]
    print('semente | melhor epoch | MAE na validação')
    for s, (_, mv, e) in enumerate(medidas):
        print(f'{s} | {e} | {mv:.4f}')
    vals = [mv for _, mv, _ in medidas]
    epocas = round(mean(e for _, _, e in medidas))
    print(f'média | {epocas} | {mean(vals):.4f} (desvio {pstdev(vals):.4f})')
    (Bt, byt), (Bv, byv) = montar(partes['treino'], [partes['validacao']], escalar=False)
    arv = crescer(Bt, byt, 4, min_folha=1)
    print(f'árvore, profundidade 4 (volume 19) | MAE na validação {mae([prever(arv, x) for x in Bv], byv):.4f}')

    print('\n3. Treino com 480 linhas e uma única medida no teste')
    (Xa, ya), (Xte2, yte2) = montar(partes['treino'] + partes['validacao'], [partes['teste']])
    testes = []
    for s in range(5):
        modelo, _, _ = treinar(Xa, ya, largura=largura, ocultas=ocultas, loss=loss, decay=decay, semente=s, epochs=epocas)
        testes.append(medir(modelo, Xte2, yte2))
    print(f'rede, {epocas} epochs, cinco sementes | MAE no teste {mean(testes):.4f} (de {min(testes):.4f} a {max(testes):.4f})')
    (Ba, bya), (Bte, byte) = montar(partes['treino'] + partes['validacao'], [partes['teste']], escalar=False)
    arv = crescer(Ba, bya, 4, min_folha=1)
    print(f'árvore, profundidade 4 | MAE no teste {mae([prever(arv, x) for x in Bte], byte):.4f}')
    print(f'média do treino | MAE no teste {mae([mean(ya)] * len(yte2), yte2):.4f}')


if __name__ == '__main__':
    main()
