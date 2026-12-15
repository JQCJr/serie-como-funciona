"""Com o mapa na mão: iteração de valor no mundo em grade.

Uso: python3 valor.py map | sweep [--gamma 0.9] | policy [--gamma 0.9] [--slip 0.2]
"""

import argparse

from mundo import ACOES, SETAS, Mundo


def q_de(mundo, v, estado, acao, gama):
    """Valor de uma ação: média, sobre os destinos, de recompensa + gama × valor do destino."""
    return sum(p * (r + gama * (0.0 if fim else v[s2]))
               for p, s2, r, fim in mundo.transicoes(estado, acao))


def varredura(mundo, v, gama):
    """Uma passada da equação de Bellman por todos os estados. Devolve a maior mudança."""
    novo, mudanca = dict(v), 0.0
    for s in mundo.estados:
        if mundo.casa(s) in 'MB':
            continue
        novo[s] = max(q_de(mundo, v, s, a, gama) for a in ACOES)
        mudanca = max(mudanca, abs(novo[s] - v[s]))
    return novo, mudanca


def resolver(mundo, gama, folga=1e-9):
    v = {s: 0.0 for s in mundo.estados}
    passadas = 0
    while True:
        v, mudanca = varredura(mundo, v, gama)
        passadas += 1
        if mudanca < folga:
            return v, passadas


def melhor_acao(mundo, v, estado, gama):
    return max(ACOES, key=lambda a: round(q_de(mundo, v, estado, a, gama), 9))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('map', 'sweep', 'policy'))
    cli.add_argument('--gamma', dest='gama', type=float, default=0.9)
    cli.add_argument('--slip', dest='escorrega', type=float, default=0.0)
    opt = cli.parse_args()
    mundo = Mundo(escorrega=opt.escorrega)
    if opt.modo == 'map':
        for linha in mundo.mapa:
            print(' '.join(linha))
        print('I início | M meta, +10 | B buraco, −10 | # parede | cada passo, −1')
    elif opt.modo == 'sweep':
        v = {s: 0.0 for s in mundo.estados}
        for n in range(1, 4):
            v, mudanca = varredura(mundo, v, opt.gama)
            print(f'depois de {n} passada(s) | maior mudança {mudanca:.3f}')
            mundo.desenhar({s: f'{x:.2f}' for s, x in v.items()})
        v, passadas = resolver(mundo, opt.gama)
        print(f'parou de mudar depois de {passadas} passadas')
    else:
        v, passadas = resolver(mundo, opt.gama)
        print(f'gama {opt.gama:g} | escorrega {opt.escorrega:g} | {passadas} passadas')
        mundo.desenhar({s: f'{x:.2f}' for s, x in v.items()})
        mundo.desenhar({s: SETAS[melhor_acao(mundo, v, s, opt.gama)] for s in mundo.estados
                        if mundo.casa(s) in 'I.'})
        print(f'valor do início | {v[mundo.inicio]:.2f}')


if __name__ == '__main__':
    main()
