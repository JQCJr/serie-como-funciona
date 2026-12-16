"""Etapa 5 · Gerar texto: um token por vez, sorteado da distribuição que o modelo
devolve.

Uso: python3 gerar.py "começo do texto" [--model modelo-base.pt] [--temp 0.8]
[--top-k 20] [--seed 1] [--n 3]
"""

import argparse
import textwrap

import torch
from torch.nn import functional as F

from bpe import Tokenizer
from treinar import carregar


@torch.no_grad()
def gerar(
    modelo, tok, texto, maximo=48, temp=0.8, top_k=20, gerador=None, parar='<|fim|>'
):
    ids = tok.codificar(texto)
    fim = tok.especial[parar]
    novos = []
    for _ in range(maximo):
        janela = torch.tensor([ids + novos])[:, -modelo.contexto :]
        logits, _ = modelo(janela)
        logits = logits[0, -1]
        if temp == 0:
            proximo = int(logits.argmax())  # sem sorteio: sempre o mais provável
        else:
            logits = logits / temp
            corte = torch.topk(logits, top_k).values[-1]
            # só os top_k mais prováveis entram no sorteio
            logits[logits < corte] = float('-inf')
            chances = F.softmax(logits, dim=-1)
            proximo = int(torch.multinomial(chances, 1, generator=gerador))
        if proximo == fim:
            break
        novos.append(proximo)
    return tok.decodificar(novos)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('texto')
    ap.add_argument('--model', default='modelo-base.pt')
    ap.add_argument('--temp', type=float, default=0.8)
    ap.add_argument('--top-k', type=int, default=20)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--n', type=int, default=3)
    a = ap.parse_args()
    torch.set_num_threads(1)
    modelo, tok = carregar(a.model), Tokenizer.carregar()
    gerador = torch.Generator().manual_seed(a.seed)
    for i in range(a.n):
        saida = gerar(modelo, tok, a.texto, temp=a.temp, top_k=a.top_k,
                      gerador=gerador)
        # linhas de até 76 caracteres, para caber na tela e na página
        linha = f'{i + 1} | {a.texto}{saida}'
        print(textwrap.fill(linha, 76, subsequent_indent='    '))
