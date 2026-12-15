"""Cache de respostas: o mesmo pedido, de novo, não precisa passar pelo modelo.

Uso: python3 cache.py
Um dia de pedidos simulado: poucas perguntas muito repetidas e muitas raras, escritas de jeitos
um pouco diferentes. Só a biblioteca padrão: o resultado é o mesmo em qualquer computador.
"""
import argparse
import random
import re
import unicodedata
from collections import OrderedDict

from modelo import ler_mensagens


class LRU:
    """Guarda até n respostas. Quando enche, descarta a usada há mais tempo,
    como o cache do volume 8."""

    def __init__(self, n):
        self.n, self.dados, self.acertos, self.pedidos = n, OrderedDict(), 0, 0

    def buscar(self, chave, calcular):
        self.pedidos += 1
        if chave in self.dados:
            self.acertos += 1
            self.dados.move_to_end(chave)
            return self.dados[chave]
        valor = calcular()
        self.dados[chave] = valor
        if len(self.dados) > self.n:
            self.dados.popitem(last=False)
        return valor


def normalizar(texto):
    """Minúsculas, sem acentos, sem pontuação e sem espaços repetidos."""
    decomposto = unicodedata.normalize('NFD', texto.lower())
    t = ''.join(c for c in decomposto if unicodedata.category(c) != 'Mn')
    return ' '.join(re.findall(r'[a-z0-9]+', t))


def variar(texto, sorteio):
    """O mesmo pedido escrito de outro jeito: caixa, pontuação final e espaços."""
    if sorteio.random() < 0.3:
        texto = texto.lower()
    if sorteio.random() < 0.3:
        texto = texto.rstrip('?.!')
    if sorteio.random() < 0.2:
        texto = '  ' + texto
    return texto


def dia(n, semente=7):
    """n pedidos: a pergunta de posição k aparece com peso 1/k (lei de Zipf)."""
    sorteio = random.Random(semente)
    perguntas = [t for t, _ in ler_mensagens()[0]['treino'] + ler_mensagens()[0]['teste']]
    sorteio.shuffle(perguntas)
    pesos = [1 / k for k in range(1, len(perguntas) + 1)]
    pedidos = [variar(sorteio.choices(perguntas, pesos)[0], sorteio) for _ in range(n)]
    return pedidos, len(perguntas)


def main():
    argparse.ArgumentParser(description=__doc__.split('\n')[0]).parse_args()
    pedidos, distintas = dia(5000)
    print(f'{len(pedidos)} pedidos | {distintas} perguntas distintas | '
          f'{len(set(pedidos))} textos distintos, contando as variações')
    print('vagas no cache | acertos, texto exato | acertos, texto normalizado')
    for n in (4, 16, 64):
        exato, normal = LRU(n), LRU(n)
        for p in pedidos:
            exato.buscar(p, lambda: None)
            normal.buscar(normalizar(p), lambda: None)
        a, b = exato.acertos / exato.pedidos, normal.acertos / normal.pedidos
        print(f'{n} | {a:.1%} | {b:.1%}')
    print('normalização:', repr(pedidos[0]))
    print('           ->', repr(normalizar(pedidos[0])))


if __name__ == '__main__':
    main()
