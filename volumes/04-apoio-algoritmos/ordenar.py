"""Parte III. Ordenar títulos: inserção, intercalação e o sorted do Python.

Uso:
  python3 ordenar.py compare
  python3 ordenar.py sorted
  python3 ordenar.py keys
  python3 ordenar.py bound
"""

import math
import sys

import catalogo


def insercao(itens):
    """Ordena uma cópia. Cada item novo anda para a esquerda até achar o lugar."""
    a, comparacoes = list(itens), 0
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0:
            comparacoes += 1
            if a[j] <= x:
                break
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a, comparacoes


def intercalacao(itens):
    """Divide ao meio, ordena cada metade e intercala as duas."""
    if len(itens) <= 1:
        return list(itens), 0
    meio = len(itens) // 2
    esq, c1 = intercalacao(itens[:meio])
    dir_, c2 = intercalacao(itens[meio:])
    saida, i, j, comparacoes = [], 0, 0, c1 + c2
    while i < len(esq) and j < len(dir_):
        comparacoes += 1
        if esq[i] <= dir_[j]:
            saida.append(esq[i])
            i += 1
        else:
            saida.append(dir_[j])
            j += 1
    return saida + esq[i:] + dir_[j:], comparacoes


class Contado:
    """Um título que conta quantas vezes o sorted o compara."""
    vezes = 0

    def __init__(self, texto):
        self.texto = texto

    def __lt__(self, outro):
        Contado.vezes += 1
        return self.texto < outro.texto


def compare():
    titulos = [t['titulo'] for t in catalogo.gerar()]
    print('títulos | inserção | intercalação | n²/4 | n·log2 n')
    for n in (500, 1000, 2000, 4000):
        parte = titulos[:n]
        a, c_ins = insercao(parte)
        b, c_int = intercalacao(parte)
        assert a == b == sorted(parte)
        print(f'{n} | {c_ins} | {c_int} | {n * n // 4} | '
              f'{round(n * math.log2(n))}')


def sorted_():
    """A contagem em ordem de chegada muda com a versão do Python: o sorted
    escolhe de outro jeito o tamanho dos trechos que ordena por inserção."""
    titulos = [t['titulo'] for t in catalogo.gerar()]
    print('títulos | sorted, em ordem de chegada | já em ordem | ao contrário')
    for n in (1000, 20000):
        linha = [str(n)]
        base = titulos[:n]
        for lista in (base, sorted(base), sorted(base, reverse=True)):
            Contado.vezes = 0
            sorted(Contado(t) for t in lista)
            linha.append(str(Contado.vezes))
        print(' | '.join(linha))


def keys():
    """Gênero em ordem, depois mais vendidos primeiro, depois título."""
    livros = catalogo.gerar()
    chave = lambda t: (t['genero'], -t['vendas'], t['titulo'])
    ordem = sorted(livros, key=chave)
    for t in ordem[:4]:
        print(catalogo.linha(t))
    # Estável: ordenar por título e depois por gênero dá o mesmo que
    # ordenar por (gênero, título), porque os empates mantêm a ordem anterior.
    duas = sorted(sorted(livros, key=lambda t: t['titulo']),
                  key=lambda t: t['genero'])
    uma = sorted(livros, key=lambda t: (t['genero'], t['titulo']))
    print('duas ordenações estáveis = uma com chave dupla |', duas == uma)


def bound():
    """Quantas comparações qualquer ordenação por comparação precisa, no pior
    caso: log2 de n!, porque cada comparação tem só duas respostas."""
    titulos = [t['titulo'] for t in catalogo.gerar()]
    print('títulos | log2(n!) | intercalação | a mais')
    for n in (100, 1000, 20000):
        piso = math.ceil(math.lgamma(n + 1) / math.log(2))
        _, c_int = intercalacao(titulos[:n])
        print(f'{n} | {piso} | {c_int} | {(c_int - piso) / piso:.1%}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    funcs = {'compare': compare, 'sorted': sorted_, 'keys': keys,
             'bound': bound}
    if cmd in funcs:
        funcs[cmd]()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
