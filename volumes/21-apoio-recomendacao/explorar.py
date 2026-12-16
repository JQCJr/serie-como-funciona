"""A matriz de clientes e títulos: tamanho, vazios e a cauda longa.

Uso: python3 explorar.py matrix | tail | split
"""

import sys
from collections import Counter

from comum import dividir, ler, titulos


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'matrix'
    compras = ler('compras.csv')
    tits = titulos()
    if modo == 'matrix':
        clientes = {c['cliente'] for c in compras}
        pares = {(c['cliente'], c['titulo']) for c in compras}
        celulas = len(clientes) * len(tits)
        print(
            f'clientes | {len(clientes)} | títulos | {len(tits)} | células | '
            f'{celulas}'
        )
        print(
            f'compras | {len(compras)} | células preenchidas | {len(pares)} '
            f'({100 * len(pares) / celulas:.1f}%)'
        )
        notas = [int(c['nota']) for c in compras if c['nota']]
        print(
            f'compras com nota | {len(notas)} | média das notas | '
            f'{sum(notas) / len(notas):.2f}'
        )
        por_cliente = sorted(Counter(c['cliente'] for c in compras).values())
        print(
            f'compras por cliente | mínimo {por_cliente[0]} | mediana '
            f'{por_cliente[len(por_cliente) // 2]} | máximo {por_cliente[-1]}'
        )
    elif modo == 'tail':
        conta = Counter(c['titulo'] for c in compras)
        ordem = [t for t, _ in conta.most_common()] + [
            t for t in tits if t not in conta
        ]
        total = len(compras)
        print('títulos mais vendidos | parte das compras')
        for n in (1, 12, 24, 60):
            print(f'{n} | {100 * sum(conta[t] for t in ordem[:n]) / total:.1f}%')
        print(
            f'títulos com até 5 compras | {sum(1 for t in tits if conta[t] <= 5)}'
        )
        print(
            f'títulos sem nenhuma compra | {sum(1 for t in tits if conta[t] == 0)}'
        )
        print('os 5 mais vendidos:')
        for t, n in conta.most_common(5):
            print(f'  {t} | {tits[t]["nome"]} | {tits[t]["genero"]} | {n} compras')
    elif modo == 'split':
        treino, validacao, teste = dividir()
        print(f'treino | {len(treino)} compras')
        print(
            f'validação | {len(validacao)} clientes, a penúltima compra de cada um'
        )
        print(f'teste | {len(teste)} clientes, a última compra de cada um')
        novos = {t for t in teste.values()} - {c['titulo'] for c in treino}
        print(f'títulos do teste que nunca aparecem no treino | {len(novos)}')
    else:
        sys.exit('Uso: python3 explorar.py matrix | tail | split')


if __name__ == '__main__':
    main()
