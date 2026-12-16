"""O catálogo do distribuidor que abastece a feira: 20.000 títulos, gerados
sempre iguais a partir de uma semente. Nada é gravado em disco.

Uso: python3 catalogo.py
"""

import random

N = 20000
PALAVRAS = (
    'Chuva Vento Papel Farol Quintal Noite Porto Mapa Janela Sertão Ponte '
    'Jardim Cidade Manhã Mar Rio Pedra Lua Areia Fogo Casa Trem Sal Ilha '
    'Nuvem Serra Estrada Café Barco Praça Feira Campo Inverno Verão Livro '
    'Carta Relógio Espelho Silêncio Tempo'
).split()
GENEROS = ['Poesia', 'Ficção', 'Infantil', 'Técnico', 'Culinária', 'História']
NOMES = (
    'Ana Bruno Carla Davi Elisa Fábio Gabriela Heitor Iara João Lia Marcos '
    'Nina Otávio Paula Rui Sara Tiago Úrsula Vítor'
).split()
SOBRENOMES = (
    'Alves Barros Campos Dias Esteves Faria Gomes Lima Moura Nunes Prado '
    'Queiroz Rocha Souza Teixeira Vidal'
).split()


def escolher(r, seq):
    """Um item de seq. Usa só random(), cuja sequência o Python garante igual
    em todas as versões para a mesma semente."""
    return seq[int(r.random() * len(seq))]


def titulo(r):
    a, b, c = escolher(r, PALAVRAS), None, None
    while b is None or b == a:
        b = escolher(r, PALAVRAS)
    while c is None or c in (a, b):
        c = escolher(r, PALAVRAS)
    if r.random() < 0.05:
        return f'{a} e {b.lower()}'
    return f'{a}, {b.lower()} e {c.lower()}'


def gerar(n=N, semente=4):
    """Lista de títulos na ordem em que chegaram ao catálogo."""
    r = random.Random(semente)
    codigos, nomes, livros = set(), set(), []
    while len(livros) < n:
        codigo = f'L{10000 + int(r.random() * 90000)}'
        nome = titulo(r)
        if codigo in codigos or nome in nomes:
            continue
        codigos.add(codigo)
        nomes.add(nome)
        livros.append({
            'codigo': codigo,
            'titulo': nome,
            'autor': f'{escolher(r, NOMES)} {escolher(r, SOBRENOMES)}',
            'genero': escolher(r, GENEROS),
            'ano': 1950 + int(r.random() * 77),
            'preco': 15 + int(r.random() * 1000) / 10,
            'vendas': int(10 ** (r.random() * 3.3)) - 1,
        })
    return livros


def linha(t):
    return (f"{t['codigo']} | {t['titulo']} | {t['autor']} | {t['genero']} | "
            f"{t['ano']} | {t['preco']:.2f} | {t['vendas']} "
            f"{'venda' if t['vendas'] == 1 else 'vendas'}")


def main():
    livros = gerar()
    print('títulos |', len(livros))
    print('os três primeiros a chegar:')
    for t in livros[:3]:
        print(' ', linha(t))
    print('o último:')
    print(' ', linha(livros[-1]))
    codigos = sorted(t['codigo'] for t in livros)
    print('menor código |', codigos[0], '| maior |', codigos[-1])
    print('vendas somadas |', sum(t['vendas'] for t in livros))


if __name__ == '__main__':
    main()
