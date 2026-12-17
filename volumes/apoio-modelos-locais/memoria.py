"""Quanto de memória um modelo de linguagem pede no Mac: weights, cache e folga.

Uso: python3 memoria.py models | cache [--context N] | macs [--bits B]
Os números dos modelos vêm das fichas do Qwen2.5; os dos Macs, das fichas da Apple,
os mesmos do volume 8.
"""

import argparse

# nome, parâmetros em bilhões, camadas, cabeças de K e V, dimensão de cada cabeça
QWEN = [
    ("Qwen2.5-0.5B", 0.49, 24, 2, 64),
    ("Qwen2.5-1.5B", 1.54, 28, 2, 128),
    ("Qwen2.5-3B", 3.09, 36, 2, 128),
    ("Qwen2.5-7B", 7.61, 28, 4, 128),
    ("Qwen2.5-14B", 14.7, 48, 8, 128),
    ("Qwen2.5-32B", 32.5, 64, 8, 128),
    ("Qwen2.5-72B", 72.7, 80, 8, 128),
]
# chip (com os núcleos de GPU do Max), memória em GB, largura de banda em GB/s
MACS = [
    ("M5 Pro", 24, 307),
    ("M5 Pro", 48, 307),
    ("M5 Pro", 64, 307),
    ("M5 Max 32 GPU", 36, 460),
    ("M5 Max 40 GPU", 64, 614),
    ("M5 Max 40 GPU", 128, 614),
    ("M5 Ultra", 96, 1200),
    ("M5 Ultra", 256, 1200),
    ("M5 Ultra", 512, 1200),
]
BITS_EFETIVOS = {
    16: 16,
    8: 8.5,
    4: 4.5,
}  # com a escala e o deslocamento de cada grupo de 64


def gb_weights(bilhoes, bits):
    return bilhoes * BITS_EFETIVOS[bits] / 8


def gb_cache(camadas, kv, dim, contexto):
    """K e V de cada camada, para cada token do contexto, em 16 bits."""
    return 2 * camadas * kv * dim * 2 * contexto / 1e9


def modelos():
    print("modelo        | 16 bits  | 8 bits   | 4 bits   | cache por 1.000 tokens")
    for nome, b, c, kv, d in QWEN:
        print(
            f"{nome:13s} | {gb_weights(b, 16):5.1f} GB | "
            f"{gb_weights(b, 8):5.1f} GB | {gb_weights(b, 4):5.1f} GB | "
            f"{gb_cache(c, kv, d, 1000) * 1000:4.0f} MB"
        )


def cache(contexto):
    print(f"contexto de {contexto} tokens, cache em 16 bits")
    for nome, b, c, kv, d in QWEN:
        w, k = gb_weights(b, 4), gb_cache(c, kv, d, contexto)
        print(
            f"{nome:13s} | weights em 4 bits {w:5.1f} GB | cache {k:5.2f} GB | "
            f"total {w + k:5.1f} GB"
        )


def macs(bits):
    print(f"weights em {bits} bits; 3/4 da memória para o modelo e o cache")
    print("maior: o maior Qwen2.5 que cabe com 8.192 tokens de contexto")
    print("teto: tokens por segundo do 7B, se só a largura de banda limitasse")
    for chip, mem, banda in MACS:
        cabem = [
            n
            for n, b, c, kv, d in QWEN
            if gb_weights(b, bits) + gb_cache(c, kv, d, 8192) <= 0.75 * mem
        ]
        maior = cabem[-1].replace("Qwen2.5-", "") if cabem else "nenhum"
        teto7 = banda / gb_weights(7.61, bits)
        print(
            f"{chip:13s} {mem:3d} GB {banda:5d} GB/s | maior: {maior:4s} | "
            f"teto: {teto7:4.0f}"
        )


def main():
    cli = argparse.ArgumentParser(
        description=__doc__.split("\n")[0], allow_abbrev=False
    )
    cli.add_argument("acao", choices=("models", "cache", "macs"))
    cli.add_argument("--context", dest="contexto", type=int, default=32768)
    cli.add_argument("--bits", type=int, choices=(16, 8, 4), default=4)
    opt = cli.parse_args()
    if opt.acao == "models":
        modelos()
    elif opt.acao == "cache":
        cache(opt.contexto)
    else:
        macs(opt.bits)


if __name__ == "__main__":
    main()
