"""Correlação e causa: o cupom faz o cliente comprar menos?

Uso: python3 causa.py [--seed 7]
Os dados são fabricados aqui, e por isso a resposta certa é conhecida: o cupom acrescenta
1 livro por ano a quem o recebe. Clientes frequentes compram cerca de 6 livros; ocasionais, 2.
A loja costuma mandar o cupom a quem compra pouco.
"""

import argparse
import random

EFEITO = 1.0


def soma(itens):
    total = 0.0
    for v in itens:
        total += v
    return total


def media(valores):
    return soma(valores) / len(valores)


def cliente(sorteio, chance_frequente, chance_ocasional):
    frequente = sorteio.random() < 0.4
    cupom = sorteio.random() < (chance_frequente if frequente else chance_ocasional)
    compras = (6.0 if frequente else 2.0) + (EFEITO if cupom else 0.0) + (sorteio.random() - 0.5) * 2
    return frequente, cupom, compras


def comparar(nome, clientes):
    com = [c for _, cup, c in clientes if cup]
    sem = [c for _, cup, c in clientes if not cup]
    print(f'{nome} | {len(com)} | {media(com):.2f} | {len(sem)} | {media(sem):.2f} | {media(com) - media(sem):+.2f}')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--seed', dest='semente', type=int, default=7)
    opt = p.parse_args()
    s = random.Random(opt.semente)
    print(f'efeito verdadeiro do cupom: {EFEITO:+.2f} livro por ano')
    print('comparação | com cupom | média | sem cupom | média | diferença')
    loja = [cliente(s, 0.2, 0.8) for _ in range(2000)]
    print('como a loja enviou: cupom para 20% dos frequentes e 80% dos ocasionais')
    comparar('todos os clientes', loja)
    comparar('só os frequentes', [c for c in loja if c[0]])
    comparar('só os ocasionais', [c for c in loja if not c[0]])
    sorteado = [cliente(s, 0.5, 0.5) for _ in range(2000)]
    print('como um experimento enviaria: cupom por sorteio, metade de cada grupo')
    comparar('todos os clientes', sorteado)
