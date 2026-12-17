"""Quantização à mão: cada weight em 8 ou 4 bits, uma escala por linha, e o que se perde.

Uso: python3 quantizar.py
Os weights são arredondados e voltam a float32 para as contas: mede-se a perda de qualidade e o
tamanho que o arquivo teria. A velocidade depende de kernels que façam a conta em inteiros.
"""
import argparse

import torch

from acervo import TIPOS, acerto, ler_acervo, ler_perguntas, media, ordenar, rr
from modelo import Modelo, ler_mensagens


def quantizar_(w, bits):
    """Simétrica, por linha: escala = maior |w| da linha / (2^(bits-1) − 1).
    Devolve o tensor reconstruído."""
    q = 2 ** (bits - 1) - 1                                  # 127 para 8 bits, 7 para 4
    escala = w.abs().amax(dim=1, keepdim=True).clamp(min=1e-12) / q
    inteiros = torch.clamp(torch.round(w / escala), -q, q)
    return inteiros * escala


def aplicar(modelo, bits):
    """Troca, no MiniLM, todo weight de duas dimensões pela versão quantizada.
    Devolve os bytes antes e depois."""
    antes = depois = 0
    with torch.no_grad():
        for nome, p in modelo.vetores.modelo.named_parameters():
            antes += p.numel() * 4
            if p.dim() == 2 and bits < 32:
                p.copy_(quantizar_(p, bits))
                # os inteiros e uma escala de 2 bytes por linha
                depois += p.numel() * bits / 8 + p.shape[0] * 2
            else:
                depois += p.numel() * 4      # biases e normalizações ficam em float32
    return antes, depois


def medidas(modelo):
    dados, temas = ler_mensagens()
    prev = modelo.classificar([t for t, _ in dados['teste']])
    feira = sum(p == c for (p, _), (_, c) in zip(prev, dados['teste'])) / len(prev)
    trechos, perguntas = ler_acervo(), ler_perguntas()
    ids = [t['id'] for t in trechos]
    m = modelo.vetores([t['titulo'] + '. ' + t['texto'] for t in trechos])
    q = modelo.vetores([p['texto'] for p in perguntas])
    ordens = [ordenar((m @ qi).tolist(), ids) for qi in q]
    a3 = media(acerto(o, p['relevantes'], 3) for p, o in zip(perguntas, ordens))
    mrr = media(rr(o, p['relevantes']) for p, o in zip(perguntas, ordens))
    return feira, a3, mrr, m


def main():
    argparse.ArgumentParser(description=__doc__.split('\n')[0]).parse_args()
    print('weights | MB do MiniLM | acerto nos temas | busca: acerto entre 3 | busca: MRR'
          ' | desvio máximo')
    base = None
    for bits in (32, 8, 4):
        modelo = Modelo()
        antes, depois = aplicar(modelo, bits)
        feira, a3, mrr, m = medidas(modelo)
        base = m if base is None else base
        desvio = (m - base).abs().max().item()
        nome = 'float32' if bits == 32 else f'int{bits}'
        mb = depois / 1e6
        print(f'{nome} | {mb:.1f} | {feira:.1%} | {a3:.4f} | {mrr:.4f} | {desvio:.4f}')


if __name__ == '__main__':
    main()
