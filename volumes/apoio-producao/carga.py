"""Carga sobre o serviço: latência por percentil e média, e vazão, com e sem batches.

Uso: python3 carga.py [--clients K] [--requests N] [--batch]
     python3 carga.py compare
"""
import argparse
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

from modelo import ler_mensagens
from servir import pedir

AQUI = Path(__file__).resolve().parent


def percentil(valores, p):
    """O valor abaixo do qual ficam p% das medidas (o mais próximo, sem interpolar)."""
    v = sorted(valores)
    return v[min(len(v) - 1, max(0, round(p / 100 * len(v)) - 1))]


def subir(em_lotes):
    """O serviço em outro processo, como em produção. Devolve o processo e o endereço."""
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        porta = s.getsockname()[1]
    cmd = [sys.executable, str(AQUI / 'servir.py'), 'run', '--port', str(porta)]
    cmd += ['--batch'] if em_lotes else []
    proc = subprocess.Popen(cmd, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{porta}'
    for _ in range(600):                                   # espera o modelo carregar
        try:
            pedir(base + '/saude')
            return proc, base
        except OSError:
            time.sleep(0.1)
    proc.kill()
    sys.exit('o serviço não respondeu')


def medir(clientes, pedidos, em_lotes):
    proc, base = subir(em_lotes)
    url = base + '/classificar'
    textos = [t for t, _ in ler_mensagens()[0]['teste']]
    for t in textos[:3]:                                   # aquece
        pedir(url, {'texto': t})
    tempos, trava = [], threading.Lock()

    def cliente(k):
        for i in range(pedidos // clientes):
            t0 = time.perf_counter()
            pedir(url, {'texto': textos[(k * 7 + i) % len(textos)]})
            with trava:
                tempos.append((time.perf_counter() - t0) * 1000)

    linhas = [threading.Thread(target=cliente, args=(k,)) for k in range(clientes)]
    t0 = time.perf_counter()
    for l in linhas:
        l.start()
    for l in linhas:
        l.join()
    seg = time.perf_counter() - t0
    _, estado = pedir(base + '/estado')
    proc.terminate()
    proc.wait()
    lote = 1.0
    if estado['lotes'] > 3:
        lote = (estado['pedidos_em_lotes'] - 3) / (estado['lotes'] - 3)
    return {'n': len(tempos), 'p50': percentil(tempos, 50), 'media': sum(tempos) / len(tempos),
            'p95': percentil(tempos, 95),
            'p99': percentil(tempos, 99),
            'vazao': len(tempos) / seg, 'lote': lote}


def linha(nome, r):
    return (f"{nome} | {r['n']} | {r['p50']:.1f} | {r['media']:.1f} | {r['p95']:.1f} | {r['p99']:.1f}"
            f" | {r['vazao']:.0f} | {r['lote']:.1f}")


def compara(pedidos=240):
    print(f'{pedidos} pedidos por linha | tempos em ms | vazão em pedidos por segundo')
    print('clientes, forma | pedidos | p50 | média | p95 | p99 | vazão | batch médio')
    for clientes in (1, 4, 16):
        for em_lotes in (False, True):
            r = medir(clientes, pedidos, em_lotes)
            print(linha(f"{clientes}, {'em batches' if em_lotes else 'um por vez'}", r))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', nargs='?', choices=('compare',))
    cli.add_argument('--clients', dest='clientes', type=int, default=4)
    cli.add_argument('--requests', dest='pedidos', type=int, default=240)
    cli.add_argument('--batch', dest='lotes', action='store_true')
    opt = cli.parse_args()
    if opt.modo == 'compare':
        compara(opt.pedidos)
        return
    r = medir(opt.clientes, opt.pedidos, opt.lotes)
    print('clientes, forma | pedidos | p50 | média | p95 | p99 | vazão | batch médio')
    print(linha(f"{opt.clientes}, {'em batches' if opt.lotes else 'um por vez'}", r))


if __name__ == '__main__':
    main()
