"""A GPU do Mac pelo PyTorch: o dispositivo mps. Precisa de um Mac com chip da Apple.

Uso: python3 mps.py check | move | float64 | sync | sweep | train | memory
"""
import argparse
import textwrap
import statistics
import sys
import time

import torch

from dispositivo import esperar

MB = 2 ** 20


def mostra_erro(rotulo, erro, primeira=True):
    """Imprime o tipo do erro e a mensagem, quebrada em linhas de até 72 caracteres."""
    texto = str(erro).split('\n')[0] if primeira else str(erro)
    print(f'{rotulo} -> {type(erro).__name__}:')
    print(textwrap.fill(texto, 72, initial_indent='    ', subsequent_indent='    ', break_on_hyphens=False))


def checa(gpu):
    print('torch', torch.__version__)
    print('MPS compilado nesta instalação:', torch.backends.mps.is_built())
    print('MPS disponível agora:', torch.backends.mps.is_available())
    x = torch.ones(3, device=gpu)
    print('torch.ones(3, device="mps") ->', x, '| x.device =', x.device)
    print(f'memória recomendada para a GPU, segundo o Metal: {torch.mps.recommended_max_memory() / 2 ** 30:.1f} GiB')


def move(gpu):
    a = torch.arange(4.0)
    b = a.to(gpu)
    print(f'a na {a.device} | b = a.to("mps") na {b.device} | a é b: {a is b}')
    print('b * 2 ->', (b * 2).tolist(), '| o resultado fica na', (b * 2).device)
    print('b.cpu() volta para a CPU:', b.cpu().device, '| b.tolist() também copia para a CPU:', b.tolist())
    try:
        a + b
    except RuntimeError as erro:
        mostra_erro('a + b, um na CPU e outro na GPU', erro)
    rede = torch.nn.Linear(4, 2).to(gpu)
    print('rede.to("mps"): o weight está na', rede.weight.device)
    try:
        rede(a)
    except RuntimeError as erro:
        mostra_erro('rede na GPU, entrada na CPU', erro)


def dupla(gpu):
    x = torch.ones(3, dtype=torch.float64)
    print('na CPU, float64 funciona:', x.dtype)
    try:
        x.to(gpu)
    except TypeError as erro:
        mostra_erro('x.to("mps")', erro, primeira=False)
    y = x.to(gpu, dtype=torch.float32)
    print('x.to("mps", dtype=torch.float32) ->', y.dtype, 'na', y.device)
    for dt in (torch.float16, torch.bfloat16):
        try:
            z = torch.ones(3, dtype=dt, device=gpu)
            print(f'{str(dt)[6:]} na GPU: funciona, soma = {z.sum().item()}')
        except Exception as erro:
            mostra_erro(f'{str(dt)[6:]} na GPU', erro)


def espera(gpu):
    x = torch.rand(4096, 4096, device=gpu)
    x @ x
    esperar(gpu)                                   # aquece: a primeira chamada prepara os kernels
    t0 = time.perf_counter()
    for _ in range(10):
        y = x @ x
    t1 = time.perf_counter()
    esperar(gpu)
    t2 = time.perf_counter()
    print('10 produtos de matrizes 4096 × 4096 na GPU')
    print(f'tempo até o Python seguir adiante: {(t1 - t0) * 1000:.1f} ms')
    print(f'tempo até a GPU terminar:          {(t2 - t0) * 1000:.1f} ms')
    t3 = time.perf_counter()
    y.sum().item()                                 # .item() também espera: precisa do número pronto
    print(f'y.sum().item() depois disso:       {(time.perf_counter() - t3) * 1000:.1f} ms')


def mede(f, dispositivo, vezes=5):
    f()
    esperar(dispositivo)
    tempos = []
    for _ in range(vezes):
        t0 = time.perf_counter()
        f()
        esperar(dispositivo)
        tempos.append(time.perf_counter() - t0)
    return statistics.median(tempos)


def varredura(gpu):
    cpu = torch.device('cpu')
    print('produto de duas matrizes n × n em float32, mediana de 5 medidas')
    print('n | CPU, ms | GPU, ms | CPU, GFLOP/s | GPU, GFLOP/s | GPU mais rápida')
    for n in (64, 128, 256, 512, 1024, 2048, 4096):
        a, b = torch.rand(n, n), torch.rand(n, n)
        ga, gb = a.to(gpu), b.to(gpu)
        tc = mede(lambda: a @ b, cpu)
        tg = mede(lambda: ga @ gb, gpu)
        fl = 2 * n ** 3 / 1e9
        print(f'{n} | {tc * 1000:.3f} | {tg * 1000:.3f} | {fl / tc:.0f} | {fl / tg:.0f} | {"sim" if tg < tc else "não"}')
    n = 4096
    a = torch.rand(n, n)
    t_ida = mede(lambda: a.to(gpu), gpu)
    print(f'copiar uma matriz {n} × {n} ({a.nbytes // MB} MiB) da CPU para a GPU: {t_ida * 1000:.1f} ms')


def treino(gpu):
    import treino as t
    cpu = torch.device('cpu')
    print('o mesmo treino de treino.py loop, na CPU e na GPU')
    print('dispositivo | loss no teste | acerto no teste | tempo')
    resultados = {}
    for d in (cpu, gpu):
        rede, (perda, acerto), seg = t.laco(dispositivo=d, mostrar=False)
        resultados[d.type] = rede
        print(f'{d.type} | {perda:.6f} | {acerto:.1%} | {seg * 1000:.0f} ms')
    a, b = (dict(resultados[k].named_parameters()) for k in ('cpu', 'mps'))
    dif = max((a[k].detach().cpu() - b[k].detach().cpu()).abs().max().item() for k in a)
    print(f'maior diferença entre os weights finais da CPU e da GPU: {dif:.1e}')


def memoria(gpu):
    mostra = lambda rotulo: print(f'{rotulo} | tensores {torch.mps.current_allocated_memory() / MB:.0f} MiB'
                                  f' | reservado pelo Metal {torch.mps.driver_allocated_memory() / MB:.0f} MiB')
    torch.mps.empty_cache()
    mostra('no começo')
    x = torch.ones(256 * MB // 4, device=gpu)    # 256 MiB de float32
    esperar(gpu)
    mostra('com 256 MiB')
    del x
    mostra('depois de del')
    torch.mps.empty_cache()
    mostra('depois de empty_cache')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('check', 'move', 'float64', 'sync', 'sweep', 'train', 'memory'))
    opt = cli.parse_args()
    if not torch.backends.mps.is_available():
        print('MPS indisponível nesta máquina. Este programa precisa de um Mac com chip da Apple.')
        print('MPS compilado nesta instalação:', torch.backends.mps.is_built())
        sys.exit(0)
    gpu = torch.device('mps')
    {'check': checa, 'move': move, 'float64': dupla, 'sync': espera, 'sweep': varredura,
     'train': treino, 'memory': memoria}[opt.modo](gpu)


if __name__ == '__main__':
    main()
