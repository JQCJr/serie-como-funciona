"""Autograd: o PyTorch anota as contas e calcula as derivadas de trás para a frente.

Uso: python3 autograd.py derivative | graph | accumulate | nograd | check | network
"""
import argparse
import textwrap
import math

import torch


def mostra_erro(rotulo, erro, primeira=True):
    """Imprime o tipo do erro e a mensagem, quebrada em linhas de até 72 caracteres."""
    texto = str(erro).split('\n')[0] if primeira else str(erro)
    print(f'{rotulo} -> {type(erro).__name__}:')
    print(textwrap.fill(texto, 72, initial_indent='    ', subsequent_indent='    ', break_on_hyphens=False))


def derivada():
    x = torch.tensor(1.5, requires_grad=True)
    y = x ** 3 - 2 * x
    y.backward()
    print('f(x) = x³ − 2x, em x = 1.5')
    print(f'f(1.5)                       = {y.item():.4f}')
    print(f'autograd, x.grad             = {x.grad.item():.4f}')
    print(f'pela regra, 3x² − 2          = {3 * 1.5 ** 2 - 2:.4f}')
    h = 1e-3
    f = lambda v: v ** 3 - 2 * v
    print(f'diferença central, h = 0.001 = {(f(1.5 + h) - f(1.5 - h)) / (2 * h):.4f}')


def caminho(fn, nivel=0, vistos=None):
    """Percorre o grafo a partir da saída, como o backward percorre."""
    vistos = set() if vistos is None else vistos
    if fn is None or id(fn) in vistos:
        return
    vistos.add(id(fn))
    nome = type(fn).__name__
    if nome == 'AccumulateGrad':
        nome += f' -> guarda em {NOMES[id(fn.variable)]}.grad'
    print('    ' * nivel + nome)
    for proximo, _ in fn.next_functions:
        caminho(proximo, nivel + 1, vistos)


NOMES = {}


def grafo():
    w = torch.tensor(0.5, requires_grad=True)
    b = torch.tensor(-1.0, requires_grad=True)
    x, alvo = torch.tensor(3.0), torch.tensor(2.0)
    NOMES.update({id(w): 'w', id(b): 'b'})
    h = torch.relu(w * x + b)
    perda = (h - alvo) ** 2
    print(f'h = relu(w·x + b) = {h.item():.2f} | perda = (h − alvo)² = {perda.item():.2f}')
    print('o grafo, lido da perda para trás:')
    caminho(perda.grad_fn, 1)
    perda.backward()
    print(f'w.grad = {w.grad.item():.2f} | b.grad = {b.grad.item():.2f} | x.grad = {x.grad}')
    print(f'à mão: d perda/d w = 2·(h − alvo)·x = {2 * (h.item() - 2.0) * 3.0:.2f}')


def acumula():
    w = torch.tensor(2.0, requires_grad=True)
    for vez in (1, 2, 3):
        (w * w).backward()
        print(f'depois do backward número {vez}: w.grad = {w.grad.item():.1f}')
    w.grad = None
    (w * w).backward()
    print(f'depois de zerar e fazer outro backward: w.grad = {w.grad.item():.1f}')


def sem_grafo():
    w = torch.tensor(2.0, requires_grad=True)
    y = w * 3
    print(f'y = w * 3       | requires_grad {y.requires_grad} | grad_fn {type(y.grad_fn).__name__}')
    with torch.no_grad():
        z = w * 3
    print(f'em torch.no_grad | requires_grad {z.requires_grad} | grad_fn {z.grad_fn}')
    d = y.detach()
    print(f'y.detach()      | requires_grad {d.requires_grad} | mesma memória {d.data_ptr() == y.data_ptr()}')
    try:
        w += 1
    except RuntimeError as erro:
        mostra_erro('w += 1 fora de no_grad', erro)
    with torch.no_grad():
        w -= 0.1
    print(f'w -= 0.1 dentro de no_grad: w = {w.item():.1f}, ainda com requires_grad {w.requires_grad}')


def confere():
    torch.manual_seed(7)
    x = torch.randn(4, dtype=torch.float64, requires_grad=True)
    f = lambda v: (torch.sigmoid(v) * v ** 2).sum()
    ok = torch.autograd.gradcheck(f, (x,), eps=1e-6, atol=1e-6)
    print('torch.autograd.gradcheck, em float64, para f(x) = soma de sigmoide(x)·x²:', ok)
    f(x).backward()
    h = 1e-6
    numerica = []
    for i in range(4):
        e = torch.zeros(4, dtype=torch.float64)
        e[i] = h
        numerica.append(((f(x.detach() + e) - f(x.detach() - e)) / (2 * h)).item())
    print('autograd  :', ' '.join(f'{v:+.6f}' for v in x.grad.tolist()))
    print('numérica  :', ' '.join(f'{v:+.6f}' for v in numerica))
    x32 = x.detach().float().requires_grad_()
    f(x32).backward()
    print(f'a mesma conta em float32 difere em até {max(abs(a - b) for a, b in zip(x32.grad.tolist(), x.grad.tolist())):.1e}')


def rede_221():
    """A rede 2–2–1 do volume 19: gradientes à mão e pelo autograd."""
    W1 = [[1.0, -1.0], [-1.0, 1.0]]
    b1 = [0.0, 0.0]
    w2 = [2.0, 2.0]
    b2 = -2.0
    x, y = (0.8, -0.7), 1.0
    # à mão, com a regra da cadeia
    z1 = [W1[j][0] * x[0] + W1[j][1] * x[1] + b1[j] for j in range(2)]
    h = [max(0.0, v) for v in z1]
    z = w2[0] * h[0] + w2[1] * h[1] + b2
    p = 1 / (1 + math.exp(-z))
    d = p - y                                   # derivada da loss em relação ao logit
    g_w2 = [d * hj for hj in h]
    g_b2 = d
    g_z1 = [d * w2[j] * (1.0 if z1[j] > 0 else 0.0) for j in range(2)]
    g_W1 = [[g_z1[j] * x[0], g_z1[j] * x[1]] for j in range(2)]
    mao = [v for linha in g_W1 for v in linha] + g_z1 + g_w2 + [g_b2]
    # com o PyTorch
    rede = torch.nn.Sequential(torch.nn.Linear(2, 2), torch.nn.ReLU(), torch.nn.Linear(2, 1)).double()
    with torch.no_grad():
        rede[0].weight.copy_(torch.tensor(W1))
        rede[0].bias.copy_(torch.tensor(b1))
        rede[2].weight.copy_(torch.tensor([w2]))
        rede[2].bias.fill_(b2)
    logit = rede(torch.tensor([x], dtype=torch.float64))
    perda = torch.nn.functional.binary_cross_entropy_with_logits(logit, torch.tensor([[y]], dtype=torch.float64))
    perda.backward()
    auto = (rede[0].weight.grad.flatten().tolist() + rede[0].bias.grad.tolist()
            + rede[2].weight.grad.flatten().tolist() + [rede[2].bias.grad.item()])
    nomes = ['w11', 'w12', 'w21', 'w22', 'b1', 'b2', 'v1', 'v2', 'c']
    print(f'logit {z:.4f} | probabilidade {p:.4f} | loss {perda.item():.4f}')
    print('parâmetro | à mão | autograd')
    for n, a, b in zip(nomes, mao, auto):
        print(f'{n} | {a + 0.0:+.4f} | {b + 0.0:+.4f}')
    print(f'maior diferença: {max(abs(a - b) for a, b in zip(mao, auto)):.1e}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('derivative', 'graph', 'accumulate', 'nograd', 'check', 'network'))
    opt = cli.parse_args()
    {'derivative': derivada, 'graph': grafo, 'accumulate': acumula, 'nograd': sem_grafo,
     'check': confere, 'network': rede_221}[opt.modo]()


if __name__ == '__main__':
    main()
