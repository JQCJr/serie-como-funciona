"""A ficha do sistema: o que decide, sobre quem, com o quê, e como estava ao ligar.

Uso: python3 ficha.py
As quatro semanas de antes (de -3 a 0) não tinham sinal: o atraso observado nelas
é o de quem não pagou nada, e serve de referência para o que vem depois.
"""

from comum import LIMIAR, PESOS, VERSAO, canal, semana

FICHA = [
    ('sistema', f'regra do sinal, modelo {VERSAO}, limiar {LIMIAR}'),
    ('decisão', 'cobrar sinal de 20% do preço ao registrar a encomenda'),
    ('afetados', 'quem encomenda; o sinal é descontado do preço na retirada'),
    ('entradas', 'páginas, canal e gênero; nada do cliente'),
    ('weights', ', '.join(f'{w:+.2f}' for w in PESOS)
     + ' (constante, páginas por 100, site, Técnico)'),
    ('controle', '1 encomenda em 10, sorteada, nunca paga sinal'),
]


def referencia():
    """Recall e alarme falso do modelo nas 400 encomendas de antes, por canal."""
    antes = []
    for n in range(-3, 1):
        for e in semana(n):
            e['sinal'] = e['pontuacao'] >= LIMIAR    # o que a regra teria feito
            antes.append(e)
    linhas = []
    for nome in ('balcão', 'site', 'todos'):
        g = [e for e in antes if nome in ('todos', canal(e))]
        atrasos = sum(e['atrasaria'] for e in g)
        vp = sum(e['sinal'] and e['atrasaria'] for e in g)
        fp = sum(e['sinal'] and not e['atrasaria'] for e in g)
        linhas.append((nome, len(g), atrasos, vp + fp, vp / atrasos,
                       fp / (len(g) - atrasos)))
    return linhas


def main():
    for campo, valor in FICHA:
        print(f'{campo:9s} | {valor}')
    print('referência: 400 encomendas das semanas -3 a 0, antes de ligar a regra')
    print('canal | encomendas | atrasos | sinais | recall | alarme falso')
    for nome, n, a, s, rec, fa in referencia():
        print(f'{nome} | {n} | {a} | {s} | {rec:.3f} | {fa:.3f}')


if __name__ == '__main__':
    main()
