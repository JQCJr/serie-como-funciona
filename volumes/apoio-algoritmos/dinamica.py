"""Parte VIII. Programação dinâmica: guardar a resposta de cada subproblema
para não refazer a conta.

Uso:
  python3 dinamica.py ways
  python3 dinamica.py shelf
"""

import random
import sys

import catalogo

VALES = (2, 5, 10)


def maneiras_ingenuas(valor, contador):
    """De quantas formas, em ordem, os vales somam o valor."""
    contador[0] += 1
    if valor == 0:
        return 1
    return sum(maneiras_ingenuas(valor - v, contador)
               for v in VALES if v <= valor)


def maneiras_memoria(valor, contador, memoria):
    """A mesma conta; cada valor é calculado uma vez e guardado."""
    contador[0] += 1
    if valor in memoria:
        return memoria[valor]
    if valor == 0:
        r = 1
    else:
        r = sum(maneiras_memoria(valor - v, contador, memoria)
                for v in VALES if v <= valor)
    memoria[valor] = r
    return r


def maneiras_tabela(valor):
    """De baixo para cima: cada casa soma as casas de valor menos um vale."""
    m = [1] + [0] * valor
    for x in range(1, valor + 1):
        m[x] = sum(m[x - v] for v in VALES if v <= x)
    return m[valor]


def ways():
    print('valor | maneiras | chamadas sem memória | '
          'chamadas com memória | casas da tabela')
    for valor in (20, 40, 60):
        c1, c2 = [0], [0]
        a = maneiras_ingenuas(valor, c1)
        b = maneiras_memoria(valor, c2, {})
        assert a == b == maneiras_tabela(valor)
        print(f'{valor} reais | {a} | {c1[0]} | {c2[0]} | {valor + 1}')
    print(f'100 reais | {maneiras_tabela(100)} | — | — | 101')


def candidatos(n, semente=9):
    """n títulos sorteados do catálogo, cada um com a largura da capa,
    de 12 a 24 cm."""
    r = random.Random(semente)
    livros, vistos, saida = catalogo.gerar(), set(), []
    while len(saida) < n:
        i = int(r.random() * len(livros))
        if i in vistos:
            continue
        vistos.add(i)
        largura = 12 + int(r.random() * 13)
        saida.append((livros[i]['titulo'], largura, livros[i]['vendas']))
    return saida


def forca_bruta(itens, largura):
    """Testa todos os subconjuntos: 2 elevado a n."""
    melhor, escolha = 0, 0
    for mascara in range(1 << len(itens)):
        cm = vendas = 0
        for i, (_, w, v) in enumerate(itens):
            if mascara >> i & 1:
                cm += w
                vendas += v
        if cm <= largura and vendas > melhor:
            melhor, escolha = vendas, mascara
    nomes = [itens[i][0] for i in range(len(itens)) if escolha >> i & 1]
    return melhor, nomes, 1 << len(itens)


def tabela(itens, largura):
    """m[i][c]: a melhor venda com os i primeiros títulos e c cm.
    Cada casa vem de duas casas da linha de cima."""
    m = [[0] * (largura + 1)]
    for _, w, v in itens:
        cima = m[-1]
        m.append([max(cima[c], cima[c - w] + v) if w <= c else cima[c]
                  for c in range(largura + 1)])
    escolha, c = [], largura
    for i in range(len(itens), 0, -1):     # de volta, da última casa
        if m[i][c] != m[i - 1][c]:
            escolha.append(itens[i - 1][0])
            c -= itens[i - 1][1]
    return m[-1][largura], escolha[::-1], len(itens) * (largura + 1)


def guloso(itens, largura):
    """Pega primeiro quem vende mais por centímetro, enquanto couber."""
    cm = vendas = 0
    for _, w, v in sorted(itens, key=lambda x: -x[2] / x[1]):
        if cm + w <= largura:
            cm += w
            vendas += v
    return vendas


def shelf():
    largura = 100
    pequenos = candidatos(16)
    print(f'vitrine | {largura} cm | '
          'os títulos vão de frente, de 12 a 24 cm cada')
    print('candidatos | método | combinações ou casas | '
          'vendas dos escolhidos')
    a, _, n_a = forca_bruta(pequenos, largura)
    b, escolha_b, n_b = tabela(pequenos, largura)
    assert a == b
    print(f'16 | todos os subconjuntos | {n_a} | {a}')
    print(f'16 | tabela | {n_b} | {b}')
    print(f'16 | guloso, vendas por cm | — | {guloso(pequenos, largura)}')
    grandes = candidatos(200)
    c, _, n_c = tabela(grandes, largura)
    print(f'200 | tabela | {n_c} | {c}')
    print(f'200 | guloso, vendas por cm | — | {guloso(grandes, largura)}')
    print('escolhidos entre os 16:')
    dados = {t: (w, v) for t, w, v in pequenos}
    for t in escolha_b:
        print(f'  {t} | {dados[t][0]} cm | {dados[t][1]} vendas')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'ways':
        ways()
    elif cmd == 'shelf':
        shelf()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
