"""Modelos e treino: nn.Module, loss, o laço de treino, DataLoader, dropout e arquivo do modelo.

Uso: python3 treino.py module | loss | compare | loop [--forget-zero-grad] | optim | dropout | save
"""
import argparse
import textwrap
import fractions
import io
import time

import torch
from torch import nn

import manual
from dispositivo import escolher, esperar


def mostra_erro(rotulo, erro, primeira=True):
    """Imprime o tipo do erro e a mensagem, quebrada em linhas de até 72 caracteres."""
    texto = str(erro).split('\n')[0] if primeira else str(erro)
    print(f'{rotulo} -> {type(erro).__name__}:')
    print(textwrap.fill(texto, 72, initial_indent='    ', subsequent_indent='    ', break_on_hyphens=False))


class Sensores(nn.Module):
    """A rede dos dois sensores do volume 19: 2 entradas, uma layer oculta ReLU, 1 logit."""

    def __init__(self, largura=4):
        super().__init__()
        self.oculta = nn.Linear(2, largura)
        self.saida = nn.Linear(largura, 1)

    def forward(self, x):
        return self.saida(torch.relu(self.oculta(x)))


def tensores(dados, dtype=torch.float32, dispositivo='cpu'):
    x = torch.tensor([[a, b] for a, b, _ in dados], dtype=dtype, device=dispositivo)
    y = torch.tensor([[float(r)] for _, _, r in dados], dtype=dtype, device=dispositivo)
    return x, y


def modulo():
    torch.manual_seed(7)
    rede = Sensores(4)
    print(rede)
    total = 0
    for nome, p in rede.named_parameters():
        print(f'{nome} | shape {tuple(p.shape)} | {p.numel()} número' + ('s' if p.numel() > 1 else ''))
        total += p.numel()
    print('total de parâmetros:', total)
    x = torch.tensor([[0.8, -0.7], [-0.9, -1.1]])
    print('rede(x) para duas leituras ->', [round(v, 4) for v in rede(x).flatten().tolist()],
          '| shape', tuple(rede(x).shape))
    w = rede.oculta.weight
    print(f'weights iniciais da layer oculta entre {w.min().item():.3f} e {w.max().item():.3f}'
          f' | limite do sorteio 1/raiz(2) = {2 ** -0.5:.3f}')


def perdas():
    bce = nn.BCEWithLogitsLoss()
    print('logit | rótulo | sigmoide e depois log, em float32 | BCEWithLogitsLoss')
    for z, y in ((2.0, 1.0), (-20.0, 1.0), (-120.0, 1.0), (120.0, 0.0)):
        zt, yt = torch.tensor([z]), torch.tensor([y])
        p = torch.sigmoid(zt)
        ingenua = -(yt * torch.log(p) + (1 - yt) * torch.log(1 - p))
        print(f'{z:+.0f} | {y:.0f} | {ingenua.item():.4f} | {bce(zt, yt).item():.4f}')
    ce = nn.CrossEntropyLoss()
    logits = torch.tensor([[2.0, 0.5, -1.0]])
    print('CrossEntropyLoss com logits [2.0, 0.5, -1.0] e a classe certa 0:', round(ce(logits, torch.tensor([0])).item(), 4))
    print('a mesma conta à mão, −log(softmax)[0]:', round(-torch.log_softmax(logits, dim=1)[0, 0].item(), 4))
    try:
        ce(logits, torch.tensor([0.0]))
    except RuntimeError as erro:
        mostra_erro('classe como 0.0 em vez de 0', erro)


def compara():
    """O treino do volume 19, passo a passo, em Python puro e em PyTorch."""
    treino = manual.cantos(32, 17)
    resultados = {}
    for dtype in (torch.float64, torch.float32):
        rede = Sensores(2).to(dtype)
        u, s, v = manual.PARTIDA_A_MAO
        with torch.no_grad():                   # os mesmos weights iniciais do volume
            rede.oculta.weight.copy_(torch.tensor([r[:2] for r in u], dtype=torch.float64))
            rede.oculta.bias.copy_(torch.tensor([r[2] for r in u], dtype=torch.float64))
            rede.saida.weight.copy_(torch.tensor([s], dtype=torch.float64))
            rede.saida.bias.fill_(v)
        x, y = tensores(treino, dtype)
        otimizador = torch.optim.SGD(rede.parameters(), lr=0.2)
        perda = nn.BCEWithLogitsLoss()
        curva = []
        for passo in range(201):
            otimizador.zero_grad()
            custo = perda(rede(x), y)
            curva.append(custo.item())
            if passo < 200:
                custo.backward()
                otimizador.step()
        resultados[dtype] = curva
    rede_py, curva_py = manual.copiar(manual.PARTIDA_A_MAO), []
    for passo in range(201):
        curva_py.append(manual.medir(rede_py, treino)['perda'])
        if passo < 200:
            rede_py = manual.passo(rede_py, treino, 0.2)
    print('128 leituras de treino, batch completo, SGD com taxa 0.2, 200 passos')
    print('passo | Python puro | PyTorch float64 | PyTorch float32')
    for k in (0, 1, 10, 50, 100, 200):
        print(f'{k} | {curva_py[k]:.10f} | {resultados[torch.float64][k]:.10f} | {resultados[torch.float32][k]:.10f}')
    for dtype in (torch.float64, torch.float32):
        dif = max(abs(a - b) for a, b in zip(curva_py, resultados[dtype]))
        print(f'maior diferença em relação ao Python puro, {str(dtype)[6:]}: {dif:.1e}')


def laco(epocas=40, lote=16, dispositivo='cpu', mostrar=True, fazer_otimizador=None, curva=None, zerar=True):
    """Treino em mini-batches com DataLoader e Adam, no plano inteiro."""
    treino, teste = manual.plano(400, 3), manual.plano(400, 4)
    x, y = tensores(treino, dispositivo=dispositivo)
    xt, yt = tensores(teste, dispositivo=dispositivo)
    torch.manual_seed(7)
    rede = Sensores(8).to(dispositivo)
    carga = torch.utils.data.DataLoader(
        torch.utils.data.TensorDataset(x, y), batch_size=lote, shuffle=True,
        generator=torch.Generator().manual_seed(7))
    otimizador = (fazer_otimizador or (lambda p: torch.optim.Adam(p, lr=0.05)))(rede.parameters())
    perda = nn.BCEWithLogitsLoss()
    if mostrar:
        print(f'treino: {len(treino)} leituras | teste: {len(teste)} | batch {lote} | '
              f'{len(carga)} passos por epoch | Adam, lr 0.05')
        print('epoch | loss no treino | acerto no treino')
    t0 = time.perf_counter()
    for epoca in range(1, epocas + 1):
        rede.train()
        for xb, yb in carga:
            if zerar:
                otimizador.zero_grad()
            custo = perda(rede(xb), yb)
            custo.backward()
            otimizador.step()
        if curva is not None:
            with torch.no_grad():
                curva.append(perda(rede(x), y).item())
        if mostrar and epoca in (1, 5, 10, 20, 40):
            rede.eval()
            with torch.no_grad():
                z = rede(x)
                print(f'{epoca} | {perda(z, y).item():.4f} | {((z >= 0).float() == y).float().mean().item():.1%}')
    esperar(torch.device(dispositivo))
    segundos = time.perf_counter() - t0
    rede.eval()
    with torch.no_grad():
        z = rede(xt)
        final = (perda(z, yt).item(), ((z >= 0).float() == yt).float().mean().item())
    if mostrar:
        print(f'teste | loss {final[0]:.4f} | acerto {final[1]:.1%}')
        print(f'tempo de treino: {segundos * 1000:.0f} ms')
    return rede, final, segundos


def otimizadores():
    opcoes = [('SGD, lr 0.2', lambda p: torch.optim.SGD(p, lr=0.2)),
              ('SGD com momentum 0.9, lr 0.02', lambda p: torch.optim.SGD(p, lr=0.02, momentum=0.9)),
              ('Adam, lr 0.05', lambda p: torch.optim.Adam(p, lr=0.05))]
    print('o treino de treino.py loop, com três otimizadores')
    print('loss no treino ao fim das epochs 1, 5, 10, 20 e 40')
    print('otimizador | 1 | 5 | 10 | 20 | 40 | acerto no teste')
    for nome, fazer in opcoes:
        curva = []
        _, (_, acerto), _ = laco(mostrar=False, fazer_otimizador=fazer, curva=curva)
        print(nome, '|', ' | '.join(f'{curva[k - 1]:.4f}' for k in (1, 5, 10, 20, 40)), f'| {acerto:.1%}')


def descarte():
    torch.manual_seed(7)
    camada = nn.Dropout(p=0.5)
    x = torch.ones(8)
    camada.train()
    print('modo train, chamada 1:', camada(x).tolist())
    print('modo train, chamada 2:', camada(x).tolist())
    camada.eval()
    print('modo eval            :', camada(x).tolist())


def arquivo():
    rede, _, _ = laco(mostrar=False)
    estado = rede.state_dict()
    print('state_dict:', ', '.join(f'{k} {tuple(v.shape)}' for k, v in estado.items()))
    buf = io.BytesIO()
    torch.save(estado, buf)
    print('torch.save gravou', buf.tell(), 'bytes')
    buf.seek(0)
    nova = Sensores(8)
    nova.load_state_dict(torch.load(buf, weights_only=True))
    x = torch.tensor([[0.8, -0.7], [-0.9, -1.1]])
    with torch.no_grad():
        print('mesmas saídas depois de carregar:', torch.equal(rede(x), nova(x)))
    suspeito = io.BytesIO()
    torch.save({'pesos': estado, 'nota': fractions.Fraction(1, 3)}, suspeito)
    suspeito.seek(0)
    try:
        torch.load(suspeito, weights_only=True)
    except Exception as erro:
        linha = next(l for l in str(erro).split('\n') if 'Unsupported global' in l)
        mostra_erro('arquivo com um objeto Python a mais, weights_only=True',
                    type(erro)(linha[linha.index('Unsupported'):linha.index(' by default') + 11]))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('module', 'loss', 'compare', 'loop', 'optim', 'dropout', 'save'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    cli.add_argument('--forget-zero-grad', dest='esquecer', action='store_true')
    opt = cli.parse_args()
    if opt.modo == 'loop':
        if opt.esquecer:
            print('sem zero_grad(): os gradientes de todos os passos se somam')
        laco(dispositivo=escolher(opt.dispositivo), zerar=not opt.esquecer)
        return
    {'module': modulo, 'loss': perdas, 'compare': compara, 'optim': otimizadores, 'dropout': descarte, 'save': arquivo}[opt.modo]()


if __name__ == '__main__':
    main()
