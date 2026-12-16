"""Tensores: forma, memória, broadcasting, tipos de número, sorteio e velocidade.

Uso: python3 tensores.py shape | strides | broadcast | dtype | random | speed
"""
import argparse
import textwrap
import random
import time

import torch


def mostra_erro(rotulo, erro, primeira=True):
    """Imprime o tipo do erro e a mensagem, quebrada em linhas de até 72 caracteres."""
    texto = str(erro).split('\n')[0] if primeira else str(erro)
    print(f'{rotulo} -> {type(erro).__name__}:')
    print(textwrap.fill(texto, 72, initial_indent='    ', subsequent_indent='    ', break_on_hyphens=False))


def forma():
    t = torch.tensor([[1, 2, 3], [4, 5, 6]])
    print('t = torch.tensor([[1, 2, 3], [4, 5, 6]])')
    print(f'shape {tuple(t.shape)} | ndim {t.ndim} | numel {t.numel()} | dtype {t.dtype} | device {t.device}')
    r = torch.tensor([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    print(f'com ponto decimal nos números (1.0, 2.0, ...): dtype {r.dtype}')
    print('t[1]        ->', t[1].tolist())
    print('t[:, 0]     ->', t[:, 0].tolist())
    print('t.sum()     ->', t.sum().item())
    print('t.sum(dim=0) ->', t.sum(dim=0).tolist(), '| soma descendo as linhas, uma por coluna')
    print('t.sum(dim=1) ->', t.sum(dim=1).tolist(), '| soma ao longo da linha, uma por linha')
    print('t @ t.T     ->', (t @ t.T).tolist())


def passos_na_memoria():
    x = torch.arange(12).reshape(3, 4)
    print('x = torch.arange(12).reshape(3, 4)')
    for linha in x.tolist():
        print('   ', ' '.join(f'{v:2d}' for v in linha))
    print(f'x   | shape {tuple(x.shape)} | stride {x.stride()} | contíguo {x.is_contiguous()}')
    xt = x.T
    print(f'x.T | shape {tuple(xt.shape)} | stride {xt.stride()} | contíguo {xt.is_contiguous()}')
    print('x.T usa a mesma memória que x:', xt.data_ptr() == x.data_ptr())
    v = x.view(2, 6)
    print(f'x.view(2, 6) | stride {v.stride()} | mesma memória {v.data_ptr() == x.data_ptr()}')
    try:
        xt.view(12)
    except RuntimeError as erro:
        mostra_erro('x.T.view(12)', erro)
    c = xt.reshape(12)
    print('x.T.reshape(12) ->', c.tolist(), '| mesma memória', c.data_ptr() == x.data_ptr())
    v[0, 0] = 100
    print('depois de v[0, 0] = 100, x[0, 0] vale', x[0, 0].item())


def broadcast():
    coluna = torch.tensor([[0], [10], [20]])
    linha = torch.tensor([[1, 2, 3, 4]])
    print('coluna (3, 1) + linha (1, 4):')
    for r in (coluna + linha).tolist():
        print('   ', ' '.join(f'{v:2d}' for v in r))
    x = torch.tensor([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    media = x.mean(dim=0)
    print(f'x (3, 2) menos a média das colunas {media.tolist()} (2,) ->', (x - media).tolist())
    print('média por linha com keepdim, shape', tuple(x.mean(dim=1, keepdim=True).shape),
          '| sem keepdim, shape', tuple(x.mean(dim=1).shape))
    try:
        torch.ones(3) + torch.ones(4)
    except RuntimeError as erro:
        mostra_erro('(3,) + (4,)', erro)


def tipos():
    print('dtype | bytes | 1 + 0.0001 | 2049 | maior número | menor passo depois de 1')
    for dt in (torch.float64, torch.float32, torch.float16, torch.bfloat16):
        um = torch.tensor(1.0, dtype=dt)
        soma = (um + torch.tensor(0.0001, dtype=dt)).item()
        n = torch.tensor(2049.0, dtype=dt).item()
        info = torch.finfo(dt)
        print(f'{str(dt)[6:]} | {um.element_size()} | {soma:.10g} | {n:.10g} | {info.max:.4g} | {info.eps:.3g}')
    print('um milhão de números ocupa, em MB:',
          ' | '.join(f'{str(dt)[6:]} {torch.empty(10**6, dtype=dt).nbytes / 1e6:g}'
                     for dt in (torch.float64, torch.float32, torch.float16, torch.bfloat16)))
    print('torch.tensor(3) tem dtype', torch.tensor(3).dtype, '| torch.tensor(3) / 2 =', (torch.tensor(3) / 2).item(),
          '| torch.tensor(3) // 2 =', (torch.tensor(3) // 2).item())


def sorteio():
    torch.manual_seed(7)
    a = torch.rand(3)
    torch.manual_seed(7)
    b = torch.rand(3)
    print('torch.manual_seed(7); torch.rand(3) ->', [round(v, 4) for v in a.tolist()])
    print('de novo com a mesma semente     ->', [round(v, 4) for v in b.tolist()], '| iguais', torch.equal(a, b))
    print('sem repetir a semente           ->', [round(v, 4) for v in torch.rand(3).tolist()])
    g = torch.Generator().manual_seed(7)
    print('torch.randperm(8, generator=g)  ->', torch.randperm(8, generator=g).tolist())
    torch.manual_seed(7)
    w = torch.nn.Linear(2, 1)
    print('nn.Linear(2, 1) logo depois da semente 7 | weight',
          [round(v, 4) for v in w.weight.flatten().tolist()], '| bias', round(w.bias.item(), 4))


def produto_em_python(a, b):
    n, m, p = len(a), len(b), len(b[0])
    colunas = [[b[k][j] for k in range(m)] for j in range(p)]
    return [[sum(x * y for x, y in zip(a[i], colunas[j])) for j in range(p)] for i in range(n)]


def velocidade(n):
    sorteio_py = random.Random(7)
    a = [[sorteio_py.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
    b = [[sorteio_py.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
    t0 = time.perf_counter()
    c_py = produto_em_python(a, b)
    t1 = time.perf_counter()
    ta, tb = torch.tensor(a, dtype=torch.float64), torch.tensor(b, dtype=torch.float64)
    ta @ tb                                   # a primeira chamada prepara a biblioteca
    t2 = time.perf_counter()
    for _ in range(10):
        c_t = ta @ tb
    t3 = time.perf_counter()
    dif = max(abs(x - y) for lx, ly in zip(c_py, c_t.tolist()) for x, y in zip(lx, ly))
    print(f'produto de duas matrizes {n} × {n}, em float64: {2 * n ** 3} operações')
    print(f'Python puro, com listas: {(t1 - t0) * 1000:.1f} ms')
    print(f'PyTorch na CPU:          {(t3 - t2) * 100:.3f} ms')
    print(f'razão: {(t1 - t0) / ((t3 - t2) / 10):.0f} vezes')
    print(f'maior diferença entre os dois resultados: {dif:.1e}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('shape', 'strides', 'broadcast', 'dtype', 'random', 'speed'))
    cli.add_argument('--size', dest='n', type=int, default=128)
    opt = cli.parse_args()
    {'shape': forma, 'strides': passos_na_memoria, 'broadcast': broadcast, 'dtype': tipos,
     'random': sorteio, 'speed': lambda: velocidade(opt.n)}[opt.modo]()


if __name__ == '__main__':
    main()
