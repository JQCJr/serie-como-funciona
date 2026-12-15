"""Sorteio previsível: uma ficha feita com random e a hora, e a mesma ficha feita com secrets.

Uso: python3 sorteio.py prever | comparar
"""

import random
import secrets
import sys

HORA_DO_PEDIDO = 1797163210     # um instante fixo, em segundos, para a saída se repetir


def ficha_fraca(instante):
    """ERRADO: o gerador comum, com a hora como semente."""
    return f'{random.Random(instante).getrandbits(64):016x}'


def descobrir_instante(ficha, por_volta_de, margem=3600):
    """Quem sabe mais ou menos a hora do pedido testa cada segundo da vizinhança."""
    for tentativas, instante in enumerate(range(por_volta_de - margem, por_volta_de + margem), 1):
        if ficha_fraca(instante) == ficha:
            return instante, tentativas
    return None, 2 * margem


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'predict'
    if modo == 'predict':
        ficha = ficha_fraca(HORA_DO_PEDIDO)
        print('ficha entregue à vítima |', ficha)
        palpite = HORA_DO_PEDIDO + 1400          # o atacante sabe a hora com erro de minutos
        instante, tentativas = descobrir_instante(ficha, palpite)
        print(f'atacante testa os segundos em volta do palpite | {tentativas} tentativas | '
              f'achou a semente: {instante == HORA_DO_PEDIDO}')
        print('ficha refeita pelo atacante |', ficha_fraca(instante))
        print('ficha do pedido seguinte, um segundo depois |', ficha_fraca(instante + 1))
    elif modo == 'compare':
        print('fonte | valores possíveis para quem sabe a hora aproximada')
        print(f'random com a hora como semente | {2 * 3600}')
        print(f'secrets, 64 bits | {2 ** 64:.2e}')
        print(f'secrets, 256 bits | {2 ** 256:.2e}')
        a, b = secrets.token_hex(8), secrets.token_hex(8)
        print('duas fichas de secrets, pedidas no mesmo instante, são iguais? |', a == b)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
