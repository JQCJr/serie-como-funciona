"""Quantos textos por segundo o MiniLM transforma em vetores, conforme o tamanho do batch.

Uso: python3 lote.py [--device cpu|mps]
"""
import argparse
import time

import comum
from embed import Vetores
from modelo import ler_mensagens


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    opt = cli.parse_args()
    d = comum.escolher(opt.dispositivo)
    v = Vetores(d)
    dados = ler_mensagens()[0]
    textos = ([t for t, _ in dados['treino'] + dados['teste']] * 4)[:256]
    v(textos[:8])                                          # aquece
    print(f'{len(textos)} textos curtos | dispositivo {d}')
    print('batch | chamadas | tempo, ms | textos por segundo')
    for lote in (1, 4, 16, 64, 256):
        comum.esperar(d)
        t0 = time.perf_counter()
        for i in range(0, len(textos), lote):
            v(textos[i:i + lote])
        comum.esperar(d)
        seg = time.perf_counter() - t0
        print(f'{lote} | {len(textos) // lote} | {seg * 1000:.0f} | {len(textos) / seg:.0f}')


if __name__ == '__main__':
    main()
