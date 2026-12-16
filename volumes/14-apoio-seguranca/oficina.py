"""Oficina: um ataque de ponta a ponta contra a loja de estudo, antes e depois dos consertos.

Encadeia quatro falhas dos outros programas. Uso: python3 oficina.py original | consertada
"""

import hashlib
import sys

import web
from senhas import ITERACOES, candidatas

TERMO = "x' UNION SELECT nome, senha FROM usuarios --"


def quebrar(resumos):
    """Testa a lista de senhas comuns contra resumos SHA-256 sem sal."""
    achadas, contas = {}, 0
    pronto = {}
    for candidata in candidatas():
        pronto[hashlib.sha256(candidata.encode()).hexdigest()] = candidata
        contas += 1
    for nome, resumo in resumos:
        if resumo in pronto:
            achadas[nome] = pronto[resumo]
    return achadas, contas


def original():
    con = web.banco()
    _, linhas = web.busca_colada(con, TERMO)
    print(f'1. busca com o termo torto | {len(linhas)} contas vazadas | ' +
          ' '.join(nome for nome, _ in linhas))
    achadas, contas = quebrar(linhas)
    print(f'2. lista de senhas comuns | {contas} resumos calculados | achadas: ' +
          ' '.join(f'{u}:{s}' for u, s in achadas.items()))
    usuario, senha = next(iter(achadas.items()))
    _, conta = web.login_separado(con, usuario, senha)
    print(f'3. entrada pela porta da frente, com a senha achada | {conta}')
    print(f'4. reserva de outra pessoa | {web.reserva_sem_dono(con, usuario, 1042)}')
    print('resultado | uma conta tomada e uma reserva alheia lida, sem quebrar cifra nenhuma')


def consertada():
    con = web.banco()
    _, linhas = web.busca_separada(con, TERMO)
    print(f'1. busca com o termo torto | {len(linhas)} contas vazadas')
    lista = len(candidatas())
    print('2. se a tabela vazasse por outro caminho | senhas com sal e função lenta')
    print(f'   testar a lista nas 2 contas custaria {lista * 2 * ITERACOES} repetições')
    _, conta = web.login_separado(con, "admin' --", 'qualquer')
    print(f'3. nome que tenta virar comando | {conta}')
    print(f'4. reserva de outra pessoa | {web.reserva_do_dono(con, "ana", 1042)}')
    print('o que os consertos não resolvem | a senha feira2026 continua fraca')
    print('   falta recusá-la no cadastro e pedir segundo fator')


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'original'
    if modo == 'original':
        original()
    elif modo == 'fixed':
        consertada()
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
