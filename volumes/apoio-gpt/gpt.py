"""Etapa 3 · O modelo: um GPT pequeno, escrito com as peças do volume 23.

Uso: python3 gpt.py describe | mask | start
"""

import math
import sys

import torch
from torch import nn
from torch.nn import functional as F

CONFIG = dict(vocab=512, contexto=96, dim=64, heads=4, blocos=3)


class Atencao(nn.Module):
    """Atenção com máscara causal: cada posição olha só para ela mesma e para as
    anteriores."""

    def __init__(self, dim, heads, contexto):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(dim, 3 * dim)
        self.saida = nn.Linear(dim, dim)
        self.register_buffer(
            'mascara', torch.tril(torch.ones(contexto, contexto, dtype=torch.bool))
        )

    def forward(self, x):
        b, t, d = x.shape
        q, k, v = self.qkv(x).split(d, dim=2)
        # (b, t, d) -> (b, heads, t, d / heads): cada head trabalha com uma fatia
        # dos vetores
        q, k, v = (
            z.view(b, t, self.heads, d // self.heads).transpose(1, 2)
            for z in (q, k, v)
        )
        pontos = q @ k.transpose(-2, -1) / math.sqrt(d // self.heads)
        pontos = pontos.masked_fill(~self.mascara[:t, :t], float('-inf'))
        pesos = F.softmax(pontos, dim=-1)
        y = (pesos @ v).transpose(1, 2).reshape(b, t, d)
        return self.saida(y)


class Bloco(nn.Module):
    def __init__(self, dim, heads, contexto):
        super().__init__()
        self.norma1 = nn.LayerNorm(dim)
        self.atencao = Atencao(dim, heads, contexto)
        self.norma2 = nn.LayerNorm(dim)
        self.mlp = nn.Sequential(
            nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim)
        )

    def forward(self, x):
        # soma residual: o bloco acrescenta, não substitui
        x = x + self.atencao(self.norma1(x))
        return x + self.mlp(self.norma2(x))


class GPT(nn.Module):
    def __init__(self, vocab, contexto, dim, heads, blocos):
        super().__init__()
        self.contexto = contexto
        self.tokens = nn.Embedding(vocab, dim)
        self.posicoes = nn.Embedding(contexto, dim)
        self.blocos = nn.Sequential(
            *[Bloco(dim, heads, contexto) for _ in range(blocos)]
        )
        self.norma = nn.LayerNorm(dim)
        self.cabeca = nn.Linear(dim, vocab, bias=False)
        # a mesma matriz lê e escreve tokens
        self.cabeca.weight = self.tokens.weight
        for (
            m
        ) in (
            self.modules()
        # pesos iniciais pequenos, como no GPT-2: a loss começa perto de ln(vocab)
        ):
            if isinstance(m, (nn.Linear, nn.Embedding)):
                nn.init.normal_(m.weight, std=0.02)
            if isinstance(m, nn.Linear) and m.bias is not None:
                nn.init.zeros_(m.bias)

    def forward(self, ids, alvos=None, peso=None):
        t = ids.shape[1]
        x = self.tokens(ids) + self.posicoes(torch.arange(t, device=ids.device))
        logits = self.cabeca(self.norma(self.blocos(x)))
        if alvos is None:
            return logits, None
        perdas = F.cross_entropy(
            logits.reshape(-1, logits.shape[-1]),
            alvos.reshape(-1),
            reduction='none',
        )
        if peso is None:
            return logits, perdas.mean()
        # o ajuste por instrução conta só as posições da resposta
        peso = peso.reshape(-1).float()
        return logits, (perdas * peso).sum() / peso.sum()


def criar():
    return GPT(**CONFIG)


def main():
    from comum import semear

    semear()
    modo = sys.argv[1] if len(sys.argv) > 1 else 'describe'
    modelo = criar()
    if modo == 'describe':
        print('parte | parâmetros')
        print(
            f'embedding de tokens (também a cabeça) | '
            f'{modelo.tokens.weight.numel()}'
        )
        print(f'embedding de posições | {modelo.posicoes.weight.numel()}')
        for i, b in enumerate(modelo.blocos, 1):
            at = sum(p.numel() for p in b.atencao.parameters())
            mlp = sum(p.numel() for p in b.mlp.parameters())
            nr = sum(p.numel() for p in b.norma1.parameters()) + sum(
                p.numel() for p in b.norma2.parameters()
            )
            print(
                f'bloco {i}: atenção {at}, MLP {mlp}, normas {nr} | {at + mlp + nr}'
            )
        print(f'norma final | {sum(p.numel() for p in modelo.norma.parameters())}')
        print(f'total | {sum(p.numel() for p in modelo.parameters())}')
    elif modo == 'mask':
        m = modelo.blocos[0].atencao.mascara[:6, :6].int()
        print('posição | pode olhar para as posições')
        for i, linha in enumerate(m.tolist()):
            print(f'{i} | ' + ' '.join('x' if v else '.' for v in linha))
    elif modo == 'start':
        # Antes do treino, o modelo espalha a probabilidade: a loss fica perto de
        # ln(512)
        ids = torch.randint(0, CONFIG['vocab'], (8, CONFIG['contexto']))
        _, perda = modelo(ids[:, :-1], ids[:, 1:])
        print(f'loss antes do treino | {perda.item():.4f}')
        print(f'ln(512) | {math.log(512):.4f}')
    else:
        sys.exit('Uso: python3 gpt.py describe | mask | start')


if __name__ == '__main__':
    main()
