"""Política direta: ajustar as chances de cada ação, sem tabela de valores (REINFORCE).

Uso: python3 politica.py learn [--baseline] | compare
     [--episodes 2000] [--step 0.1] [--gamma 0.9] [--seed 7]
"""

import argparse
import math
import random

from mundo import ACOES, SETAS, Mundo

NOMES = list(ACOES)
LIMITE = 50


def chances(pref, estado):
    """Softmax das preferências: números quaisquer viram chances que somam 1."""
    maior = max(pref[(estado, a)] for a in NOMES)
    pesos = [math.exp(pref[(estado, a)] - maior) for a in NOMES]
    soma = sum(pesos)
    return [p / soma for p in pesos]


def viver(mundo, pref, sorteio):
    """Um episódio inteiro, sem aprender nada no caminho. Devolve os passos vividos."""
    estado, passos = mundo.inicio, []
    for _ in range(LIMITE):
        acao = sorteio.choices(NOMES, chances(pref, estado))[0]
        destino, recompensa, fim = mundo.agir(estado, acao, sorteio)
        passos.append((estado, acao, recompensa))
        if fim:
            break
        estado = destino
    return passos


def aprender_de(passos, pref, base, passo, gama, usar_base):
    """Depois do episódio: sobe a chance das ações seguidas de retorno alto, e desce as outras."""
    retorno = 0.0
    for estado, acao, recompensa in reversed(passos):
        retorno = recompensa + gama * retorno          # o retorno dali em diante
        vantagem = retorno - (base[estado] if usar_base else 0.0)
        if usar_base:
            base[estado] += 0.1 * (retorno - base[estado])   # a base é o retorno médio visto ali
        p = chances(pref, estado)
        for a, pa in zip(NOMES, p):
            # derivada do log da chance da ação tomada: 1 − p para ela, −p para as outras
            pref[(estado, a)] += passo * vantagem * ((1.0 if a == acao else 0.0) - pa)


def treinar(mundo, episodios, passo, gama, semente, usar_base):
    sorteio = random.Random(semente)
    pref = {(s, a): 0.0 for s in mundo.estados for a in NOMES}
    base = {s: 0.0 for s in mundo.estados}
    somas = []
    for _ in range(episodios):
        passos = viver(mundo, pref, sorteio)
        aprender_de(passos, pref, base, passo, gama, usar_base)
        somas.append(sum(r for _, _, r in passos))
    return pref, somas


def media(lista):
    return sum(lista) / len(lista)


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('learn', 'compare'))
    cli.add_argument('--baseline', dest='base', action='store_true', help='subtrai do retorno a média vista no estado')
    cli.add_argument('--episodes', dest='episodios', type=int, default=2000)
    cli.add_argument('--step', dest='passo', type=float, default=0.1)
    cli.add_argument('--gamma', dest='gama', type=float, default=0.9)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    mundo = Mundo()
    if opt.modo == 'learn':
        pref, somas = treinar(mundo, opt.episodios, opt.passo, opt.gama, opt.semente, opt.base)
        print(f'{opt.episodios} episódios | passo {opt.passo:g} | gama {opt.gama:g}'
              f' | {"com" if opt.base else "sem"} base | semente {opt.semente}')
        bloco = max(1, opt.episodios // 5)
        for i in range(0, opt.episodios, bloco):
            print(f'episódios {i + 1:>4} a {i + bloco:>4} | retorno médio {media(somas[i:i + bloco]):+7.2f}')
        print('chances no início | ' + ' | '.join(
            f'{a} {p:.2f}' for a, p in zip(NOMES, chances(pref, mundo.inicio))))
        mundo.desenhar({s: SETAS[max(NOMES, key=lambda a: pref[(s, a)])] for s in mundo.estados})
    else:
        print(f'20 sementes | {opt.episodios} episódios cada | passo {opt.passo:g}')
        print('variante | retorno médio, primeiros 200 | últimos 200 | sementes com média final acima de 6')
        for usar_base, nome in ((False, 'sem base'), (True, 'com base')):
            ini, fim, boas = [], [], 0
            for semente in range(20):
                _, somas = treinar(mundo, opt.episodios, opt.passo, opt.gama, semente, usar_base)
                ini.append(media(somas[:200]))
                fim.append(media(somas[-200:]))
                boas += media(somas[-200:]) > 6
            print(f'{nome} | {media(ini):+.2f} | {media(fim):+.2f} | {boas} de 20')


if __name__ == '__main__':
    main()
