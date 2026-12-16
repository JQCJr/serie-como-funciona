"""A avaliação de impacto antes de ligar: quem a regra atinge, e quem paga o erro.

Uso: python3 impacto.py
Usa as 400 encomendas das semanas -3 a 0, como a ficha. Nenhuma pagava sinal: o
programa aplica a regra a elas e conta, por grupo, os sinais, os alarmes falsos e
o dinheiro adiantado sem motivo. O preço vai de R$ 30 a R$ 120, em centavos no
código, e o sinal é 20% dele.
"""

from comum import LIMIAR, canal, semana

GRUPOS = (('balcão', 1), ('balcão', 0), ('site', 1), ('site', 0))


def antes():
    """As encomendas de antes, com o que a regra teria decidido."""
    lista = [e for n in range(-3, 1) for e in semana(n)]
    for e in lista:
        e['sinal'] = e['pontuacao'] >= LIMIAR
    return lista


def main():
    lista = antes()
    falsos = [e for e in lista if e['sinal'] and not e['atrasaria']]
    print('antes de ligar | semanas -3 a 0 | 400 encomendas')
    print('grupo | encomendas | sinais | alarmes falsos | parte | '
          'R$ adiantados sem motivo')
    for nome, tecnico in GRUPOS:
        g = [e for e in lista if canal(e) == nome and e['tecnico'] == tecnico]
        s = sum(e['sinal'] for e in g)
        f = [e for e in falsos if e in g]
        reais = sum(e['preco'] for e in f) * 0.2 / 100
        rotulo = f'{nome}, {"Técnico" if tecnico else "outros"}'
        print(f'{rotulo} | {len(g)} | {s} | {len(f)} | '
              f'{len(f) / len(falsos):.0%} | {reais:.2f}')
    s = sum(e['sinal'] for e in lista)
    reais = sum(e['preco'] for e in falsos) * 0.2 / 100
    print(f'todos | {len(lista)} | {s} | {len(falsos)} | 100% | {reais:.2f}')
    print(f'por semana | {len(lista) / 4:.0f} | {s / 4:.1f} | '
          f'{len(falsos) / 4:.1f} | | {reais / 4:.2f}')


if __name__ == '__main__':
    main()
