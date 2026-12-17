"""Menos bits por weight: o Qwen do volume com 16, 8, 4, 3 e 2 bits, medidos no mesmo texto.

Uso: python3 quantizar.py
Cada weight das camadas lineares e da tabela de embeddings vira um inteiro de b bits.
Em grupos de 64 weights, cada grupo guarda uma escala e um deslocamento, como no MLX.
Aqui os inteiros voltam a ser números reais antes da conta: mede-se o erro, não a velocidade.
"""
import gc
import math
import textwrap
from pathlib import Path

import torch

import comum
from gerar import REGRAS, carregar

AQUI = Path(__file__).resolve().parent
GRUPO = 64
PERGUNTA = 'Até que dia posso retirar um livro reservado?'


def quantizar(w, bits):
    """Arredonda w para 2**bits níveis por grupo de 64 e devolve os valores reconstruídos."""
    g = w.reshape(-1, GRUPO)
    menor, maior = g.min(dim=1, keepdim=True).values, g.max(dim=1, keepdim=True).values
    escala = ((maior - menor) / (2 ** bits - 1)).clamp(min=1e-8)
    q = torch.round((g - menor) / escala)                   # inteiros de 0 a 2**bits - 1
    return (q * escala + menor).reshape(w.shape)


def bytes_guardados(modelo, bits):
    """Os bytes que o modelo ocupa: b bits por weight quantizado, mais 2 + 2 bytes por grupo."""
    total = 0
    for nome, p in modelo.named_parameters():
        if bits < 16 and p.dim() == 2:
            total += p.numel() * bits / 8 + p.numel() / GRUPO * 4
        else:
            total += p.numel() * 2                           # normas e vieses ficam em 16 bits
    return total


def loss_regulamento(tok, modelo):
    ids = tok((AQUI / 'acervo' / 'regulamento.txt').read_text(encoding='utf-8'),
              return_tensors='pt')['input_ids']
    with torch.no_grad():
        return modelo(input_ids=ids, labels=ids).loss.item(), ids.shape[1]


def main():
    mensagens = [{'role': 'system', 'content': 'Responda em uma frase, só com base neste regulamento: ' + REGRAS},
                 {'role': 'user', 'content': PERGUNTA}]
    print(f'pergunta: {PERGUNTA}')
    for bits in (16, 8, 4, 3, 2):
        tok, modelo = carregar()
        if bits < 16:
            with torch.no_grad():
                for p in modelo.parameters():
                    if p.dim() == 2:                         # matrizes; a do fim é a mesma das embeddings
                        for k in range(0, p.shape[0], 4096):  # aos pedaços, para caber na memória
                            p[k:k + 4096] = quantizar(p[k:k + 4096], bits)
        perda, n = loss_regulamento(tok, modelo)
        ids = tok.apply_chat_template(mensagens, add_generation_prompt=True,
                                      return_tensors='pt', return_dict=True)
        with torch.no_grad():
            saida = modelo.generate(**ids, max_new_tokens=20, do_sample=False)
        texto = ' '.join(tok.decode(saida[0, ids['input_ids'].shape[1]:], skip_special_tokens=True).split())
        texto = ''.join(c if ord(c) < 256 else '?' for c in texto)   # outros alfabetos viram ?
        print(f'{bits:>2} bits | weights {bytes_guardados(modelo, bits) / 1e9:.3f} GB | '
              f'loss {perda:.3f} | perplexidade {math.exp(perda):.1f}')
        print(textwrap.fill(texto, 72, initial_indent='   -> ', subsequent_indent='      '))
        del modelo
        gc.collect()                                         # um modelo por vez na memória
    print(f'{n} tokens do regulamento; {comum.TEXTO[0]}')


if __name__ == '__main__':
    main()
