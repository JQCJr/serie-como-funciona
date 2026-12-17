"""A feira: regulamento, perguntas frequentes, catálogo e a busca que monta o
contexto de cada pergunta.

Uso: python3 feira.py search "pergunta" [--k 3] | title 412
"""

import argparse
import random
import re
import textwrap
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SEMENTE = 29
GENEROS = ['Poesia', 'Ficção', 'Infantil', 'Técnico', 'História', 'Culinária']
PALAVRAS = ('mar chuva porto janela farol papel vento quintal ponte noite manhã '
            'mapa').split()


def sem_acento(texto):
    normal = unicodedata.normalize('NFD', texto.lower())
    return ''.join(c for c in normal if unicodedata.category(c) != 'Mn')


VAZIAS = {
    sem_acento(p)
    for p in (
        'a o as os um uma de da do das dos e em no na nos nas por para com que '
        'se eu meu minha é ou qual quais como quando onde posso tem há ao à'
    ).split()
}


def palavras(texto):
    """Os radicais de um texto: as cinco primeiras letras de cada palavra, sem
    acento e sem as palavras vazias. Retirar e retirados contam como iguais."""
    todas = re.findall(r'\w+', sem_acento(texto))
    return {p[:5] for p in todas if p not in VAZIAS}


def secoes():
    """As seções do regulamento e das perguntas frequentes: {id: (nome, texto)}."""
    s = {}
    for nome in ('regulamento.txt', 'perguntas_frequentes.txt'):
        atual = None
        texto = (RAIZ / 'fontes' / nome).read_text(encoding='utf-8')
        for linha in texto.splitlines():
            if linha.startswith('## '):
                atual, titulo = [p.strip() for p in linha[3:].split('|')]
                s[atual] = [titulo, '']
            elif atual and linha.strip():
                s[atual][1] = (s[atual][1] + ' ' + linha.strip()).strip()
    return {k: tuple(v) for k, v in s.items()}


def catalogo():
    """80 títulos, de 401 a 480, com gênero, páginas, preço e estoque."""
    sorteio = random.Random(SEMENTE)
    tits = {}
    for n in range(401, 481):
        a, b = sorteio.sample(PALAVRAS, 2)
        tits[n] = dict(
            nome=f'{a.capitalize()} e {b}',
            genero=sorteio.choice(GENEROS),
            paginas=sorteio.randrange(48, 481, 8),
            preco=sorteio.randrange(2990, 11991, 100) / 100,
            estoque=sorteio.randrange(0, 13),
        )
    return tits


def mostrar(texto, largura=76):
    """Imprime quebrando as linhas longas, com dois espaços na continuação."""
    for linha in texto.split('\n'):
        print(textwrap.fill(linha, largura, subsequent_indent='  ') or '')


def reais(valor):
    return f'R$ {valor:.2f}'.replace('.', ',')


def linha_titulo(n, t):
    return (
        f'[T{n}] {t["nome"]} | {t["genero"]} | {t["paginas"]} páginas | '
        f'{reais(t["preco"])} | {t["estoque"]} em estoque'
    )


def contexto(pergunta, k=3):
    """O que a aplicação manda ao modelo junto com a pergunta: a linha do título
    citado, se ele existir, e as k seções com mais radicais em comum."""
    linhas = []
    tits = catalogo()
    for n in re.findall(r't[íi]tulo (\d{3})', pergunta.lower()):
        if int(n) in tits:
            linhas.append(linha_titulo(int(n), tits[int(n)]))
    q = palavras(pergunta)
    textos = {i: palavras(n + ' ' + t) for i, (n, t) in secoes().items()}
    # um radical presente em poucas seções pesa mais que um presente em muitas
    df = {}
    for rad in textos.values():
        for r in rad:
            df[r] = df.get(r, 0) + 1
    pontos = []
    for ident, rad in textos.items():
        peso = sum(1 / df[r] for r in q & rad)
        if peso:
            pontos.append((-peso, ident))
    for _, ident in sorted(pontos)[:k]:
        nome, texto = secoes()[ident]
        linhas.append(f'[{ident}] {nome}: {texto}')
    return linhas


def main():
    ap = argparse.ArgumentParser(description='A feira e a busca')
    ap.add_argument('mode', choices=['search', 'title'])
    ap.add_argument('arg')
    ap.add_argument('--k', type=int, default=3)
    a = ap.parse_args()
    if a.mode == 'search':
        linhas = contexto(a.arg, a.k)
        for linha in linhas:
            mostrar(linha)
        if not linhas:
            print('nenhuma seção tem radicais em comum com a pergunta')
    else:
        n = int(a.arg)
        t = catalogo().get(n)
        print(linha_titulo(n, t) if t else f'título {n}: não está no catálogo')


if __name__ == '__main__':
    main()
