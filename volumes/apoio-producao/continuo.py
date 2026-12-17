"""Batch fixo ou contínuo, e o cache de atenção reservado inteiro ou em páginas:
uma simulação de um servidor de modelo de linguagem, sem modelo.

Uso: python3 continuo.py [--vagas 4] [--pedidos 16]
"""

import argparse
import random

PASSO_MS = 25  # um passo gera um token para cada vaga ocupada
CONTEXTO = 8192  # tokens reservados por pedido no esquema sem páginas
PAGINA = 16  # tokens por página de cache
PROMPT = 200  # tokens do pedido, iguais em todos


def tamanhos(n):
    """Quantos tokens cada resposta tem: muitas curtas, poucas longas."""
    r = random.Random(7)
    return [r.choice((20, 30, 40, 60, 80, 120, 400)) for _ in range(n)]


def fixo(resp, vagas):
    """Entram `vagas` pedidos; os seguintes esperam o mais longo do grupo acabar."""
    fim, t = [], 0
    for i in range(0, len(resp), vagas):
        grupo = resp[i : i + vagas]
        fim += [t + k for k in grupo]
        t += max(grupo)
    return fim, t


def continuo(resp, vagas):
    """A cada passo, um pedido que acabou libera a vaga para o próximo da fila."""
    fila, ativos, fim, t = list(enumerate(resp)), {}, [0] * len(resp), 0
    while fila or ativos:
        while fila and len(ativos) < vagas:
            i, k = fila.pop(0)
            ativos[i] = k
        t += 1
        for i in list(ativos):
            ativos[i] -= 1
            if ativos[i] == 0:
                fim[i] = t
                del ativos[i]
    return fim, t


def p95(xs):
    xs = sorted(xs)
    return xs[round(0.95 * (len(xs) - 1))]


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('--vagas', type=int, default=4)
    cli.add_argument('--pedidos', type=int, default=16)
    a = cli.parse_args()
    resp = tamanhos(a.pedidos)
    print(f'{a.pedidos} pedidos, {a.vagas} vagas, {PASSO_MS} ms por passo')
    print(f'tokens de resposta: {" ".join(map(str, resp))}')
    print('batch | espera média, s | p95, s | tudo pronto, s | vagas ocupadas')
    for nome, f in (('fixo', fixo), ('contínuo', continuo)):
        fim, passos = f(resp, a.vagas)
        uso = sum(resp) / (passos * a.vagas)
        print(
            f'{nome} | {sum(fim) / len(fim) * PASSO_MS / 1000:.2f} | '
            f'{p95(fim) * PASSO_MS / 1000:.2f} | {passos * PASSO_MS / 1000:.2f} | '
            f'{uso:.0%}'
        )
    usados = [PROMPT + k for k in resp[: a.vagas]]
    paginas = [-(-u // PAGINA) * PAGINA for u in usados]
    print(
        f'cache de {a.vagas} pedidos, em tokens | usado | reservado inteiro | '
        f'em páginas de {PAGINA}'
    )
    print(f'total | {sum(usados)} | {CONTEXTO * a.vagas} | {sum(paginas)}')
    print(
        f'parte desperdiçada | | {1 - sum(usados) / (CONTEXTO * a.vagas):.0%} | '
        f'{1 - sum(usados) / sum(paginas):.0%}'
    )


if __name__ == '__main__':
    main()
