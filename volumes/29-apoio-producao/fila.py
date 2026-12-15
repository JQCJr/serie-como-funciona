"""A fila de um serviço, simulada: perto da capacidade, a espera cresce sem proporção.

Uso: python3 fila.py [--service-ms S] [--requests N]
Pedidos chegam ao acaso, um por vez, e um único atendente leva, em média, S ms por pedido.
Só a biblioteca padrão: o resultado é o mesmo em qualquer computador.
"""
import argparse
import random


def simular(chegadas_por_s, atendimento_ms, n, semente=7):
    """Os tempos de resposta (espera + atendimento), em ms, e a média de pedidos no sistema."""
    sorteio = random.Random(semente)
    t, livre, respostas = 0.0, 0.0, []
    for _ in range(n):
        t += sorteio.expovariate(chegadas_por_s / 1000)    # o próximo pedido chega
        inicio = max(t, livre)                             # espera o atendente ficar livre
        livre = inicio + sorteio.expovariate(1 / atendimento_ms)
        respostas.append(livre - t)
    return respostas, sum(respostas) / livre     # Little: L = λ · W = soma dos tempos / duração


def p95(v):
    return sorted(v)[int(0.95 * len(v)) - 1]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--service-ms', dest='s', type=float, default=12.5)
    cli.add_argument('--requests', dest='n', type=int, default=200000)
    opt = cli.parse_args()
    capacidade = 1000 / opt.s
    print(f'atendimento médio {opt.s} ms: capacidade de {capacidade:.0f} pedidos por segundo'
          f' | {opt.n} pedidos por linha')
    print('ocupação | chegadas/s | resposta média, ms | teoria, ms | p95, ms'
          ' | pedidos no sistema')
    for rho in (0.5, 0.7, 0.8, 0.9, 0.95, 0.99):
        lam = rho * capacidade
        r, L = simular(lam, opt.s, opt.n)
        teoria = opt.s / (1 - rho)                         # fila M/M/1: S / (1 − ρ)
        media = sum(r) / len(r)
        print(f'{rho:.0%} | {lam:.0f} | {media:.1f} | {teoria:.1f} | {p95(r):.1f} | {L:.1f}')


if __name__ == '__main__':
    main()
