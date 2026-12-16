"""O que a repetição faz: dois modelos, treinados com e sem as cópias, completam o
regulamento e as fichas do catálogo.

Uso: python3 memoria.py   (pede modelo-base.pt e modelo-repeticoes.pt)
"""

import re

import torch

from bpe import Tokenizer
from comum import CORPUS, RAIZ
from gerar import gerar
from treinar import avaliar, carregar, codificar


def regras():
    """Cada regra como no corpus: 'REG-1. Funcionamento.' e o texto que vem depois.
    """
    pares = []
    for arquivo in ('regulamento.txt', 'perguntas_frequentes.txt'):
        linhas = (
            (RAIZ / 'fontes' / arquivo).read_text(encoding='utf-8').splitlines()
        )
        for i, l in enumerate(linhas):
            if l.startswith('## '):
                codigo, nome = l[3:].split(' | ')
                pares.append((f'{codigo}. {nome}.', ' ' + linhas[i + 1]))
    return pares


def fichas():
    """Os 100 primeiros títulos do treino: 'Título 083, Mar de vento.' e o número de
    páginas."""
    achados = re.findall(
        r'(Título \d{3}, [^.]+\.) \w+, (\d+) páginas',
        (CORPUS / 'treino.txt').read_text(encoding='utf-8'),
    )
    return achados[:100]


def main():
    torch.set_num_threads(1)
    tok = Tokenizer.carregar()
    validacao = codificar(tok, 'validacao.txt')
    print(
        'modelo | loss de validação | regras decoradas | fichas com as páginas '
        'certas'
    )
    for nome in ('modelo-base.pt', 'modelo-repeticoes.pt'):
        modelo = carregar(nome)
        iguais = 0
        for inicio, resto in regras():
            saida = gerar(
                modelo, tok, inicio, maximo=len(tok.codificar(resto)), temp=0
            )
            iguais += saida.startswith(resto)
        paginas = sum(
            f' {p} páginas' in gerar(modelo, tok, inicio, maximo=8, temp=0)
            for inicio, p in fichas()
        )
        print(
            f'{nome} | {avaliar(modelo, validacao, torch.device("cpu")):.3f} | '
            f'{iguais} de {len(regras())} | {paginas} de 100'
        )


if __name__ == '__main__':
    main()
