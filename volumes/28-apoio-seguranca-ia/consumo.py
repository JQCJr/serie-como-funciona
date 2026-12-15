"""Consumo sem limite: um agente que não para, e o que três limites fazem com a conta.

Não há modelo: o programa só soma o tamanho dos pedidos, como custo.py no volume de agentes.
Uso: python3 consumo.py loop | limits
"""

import sys

INSTRUCAO = 1500        # caracteres fixos de instrução e descrição das ferramentas
POR_RODADA = 250        # caracteres que cada rodada acrescenta ao histórico
PRECO = 4               # caracteres por token, uma aproximação para fazer a conta


def conta(rodadas, por_rodada=POR_RODADA):
    """Cada pedido reenvia tudo: o total cresce com o quadrado do número de rodadas."""
    total = 0
    for n in range(rodadas):
        total += INSTRUCAO + n * por_rodada
    return total


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'loop'
    if modo == 'loop':
        print('rodadas | caracteres enviados no total | tokens, a 4 caracteres por token')
        for rodadas in (4, 10, 50, 200, 1000):
            total = conta(rodadas)
            print(f'{rodadas} | {total} | {total // PRECO}')
        print(f'de 4 para 1000 rodadas, a conta cresce {conta(1000) / conta(4):.0f} vezes')
    elif modo == 'limits':
        print('situação | rodadas executadas | caracteres enviados')
        print(f'tarefa normal, 4 rodadas | 4 | {conta(4)}')
        print(f'loop provocado, sem limite, parado à mão na rodada 1000 | 1000 | {conta(1000)}')
        print(f'loop provocado, limite de 6 rodadas | 6 | {conta(6)}')
        grande = conta(6, por_rodada=20000)
        print(f'limite de 6 rodadas, documento de 20 mil caracteres por rodada | 6 | {grande}')
        teto = 12000
        rodadas = 0
        while conta(rodadas + 1, 20000) <= teto:
            rodadas += 1
        print(f'o mesmo, com teto de {teto} caracteres por tarefa | {rodadas} | '
              f'{conta(rodadas, 20000)}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
