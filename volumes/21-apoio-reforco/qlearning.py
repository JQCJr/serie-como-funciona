"""Sem o mapa: aprender o valor de cada ação por tentativa, com Q-learning e Sarsa.

Uso: python3 qlearning.py steps | learn | compare | cliff
     [--episodes 500] [--alpha 0.5] [--gamma 0.9] [--epsilon 0.1] [--seed 7] [--slip 0]
"""

import argparse
import random

from mundo import ACOES, PENHASCO, SETAS, Mundo, epsilon_gulosa, politica_gulosa

LIMITE = 200          # passos por episódio, para um agente perdido não rodar para sempre


def tabela(mundo):
    return {(s, a): 0.0 for s in mundo.estados for a in ACOES}


def episodio(mundo, q, alfa, gama, epsilon, sorteio, regra='q', narrar=None):
    """Um episódio com aprendizado. Devolve a soma das recompensas.

    regra 'q': o alvo usa a melhor ação do estado seguinte (Q-learning).
    regra 'sarsa': o alvo usa a ação que o agente de fato vai tomar (Sarsa)."""
    estado, total = mundo.inicio, 0.0
    acao = epsilon_gulosa(q, estado, epsilon, sorteio)
    for passo in range(LIMITE):
        destino, recompensa, fim = mundo.agir(estado, acao, sorteio)
        proxima = epsilon_gulosa(q, destino, epsilon, sorteio)
        if fim:
            futuro = 0.0
        elif regra == 'q':
            futuro = max(q[(destino, a)] for a in ACOES)
        else:
            futuro = q[(destino, proxima)]
        alvo = recompensa + gama * futuro
        erro = alvo - q[(estado, acao)]              # o erro de diferença temporal
        if narrar is not None and passo < narrar:
            print(f'{estado} {acao:8} → {destino} | r {recompensa:+.0f} | alvo {alvo:+.2f}'
                  f' | Q antes {q[(estado, acao)]:+.2f} | erro {erro:+.2f}'
                  f' | Q depois {q[(estado, acao)] + alfa * erro:+.2f}')
        q[(estado, acao)] += alfa * erro
        total += recompensa
        if fim:
            break
        estado, acao = destino, proxima
    return total


def treinar(mundo, episodios, alfa, gama, epsilon, semente, regra='q'):
    sorteio, q, retornos = random.Random(semente), tabela(mundo), []
    for _ in range(episodios):
        retornos.append(episodio(mundo, q, alfa, gama, epsilon, sorteio, regra))
    return q, retornos


def caminho(mundo, q, limite=40):
    """Segue a política gulosa a partir do início, sem sorteio de exploração nem escorregão."""
    estado, casas = mundo.inicio, [mundo.inicio]
    pol = politica_gulosa(mundo, q)
    while mundo.casa(estado) != 'M' and len(casas) <= limite:
        destino = mundo.mover(estado, pol[estado])
        if mundo.casa(destino) == 'B' or destino == estado:
            return casas + [destino], False
        estado = destino
        casas.append(estado)
    return casas, mundo.casa(estado) == 'M'


def media(lista):
    return sum(lista) / len(lista)


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('steps', 'learn', 'compare', 'cliff'))
    cli.add_argument('--episodes', dest='episodios', type=int, default=500)
    cli.add_argument('--alpha', dest='alfa', type=float, default=0.5)
    cli.add_argument('--gamma', dest='gama', type=float, default=0.9)
    cli.add_argument('--epsilon', type=float, default=0.1)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    cli.add_argument('--slip', dest='escorrega', type=float, default=0.0)
    opt = cli.parse_args()

    if opt.modo == 'steps':
        mundo, q, sorteio = Mundo(), tabela(Mundo()), random.Random(opt.semente)
        print('o primeiro episódio, passo a passo | tabela Q começa em zero')
        total = episodio(mundo, q, opt.alfa, opt.gama, opt.epsilon, sorteio, narrar=6)
        print(f'soma das recompensas do episódio | {total:+.0f}')
        return

    if opt.modo == 'learn':
        mundo = Mundo(escorrega=opt.escorrega)
        q, retornos = treinar(mundo, opt.episodios, opt.alfa, opt.gama, opt.epsilon, opt.semente)
        print(f'{opt.episodios} episódios | alfa {opt.alfa:g} | gama {opt.gama:g}'
              f' | epsilon {opt.epsilon:g} | semente {opt.semente}')
        bloco = max(1, opt.episodios // 5)
        for i in range(0, opt.episodios, bloco):
            print(f'episódios {i + 1:>4} a {i + bloco:>4} | retorno médio {media(retornos[i:i + bloco]):+7.2f}')
        mundo.desenhar({s: SETAS[a] for s, a in politica_gulosa(mundo, q).items()})
        casas, chegou = caminho(mundo, q)
        print(f'caminho guloso | {len(casas) - 1} passos | {"chega à meta" if chegou else "não chega"}')
        print(f'maior Q do início | {max(q[(mundo.inicio, a)] for a in ACOES):.2f}')
        return

    if opt.modo == 'compare':
        mundo = Mundo(escorrega=opt.escorrega)
        print(f'20 sementes | {opt.episodios} episódios cada | alfa {opt.alfa:g} | gama {opt.gama:g}')
        print('epsilon | retorno médio, todos os episódios | últimos 100 | política final chega à meta')
        for epsilon in (0.0, 0.01, 0.1, 0.3, 1.0):
            todos, fim, chegam = [], [], 0
            for semente in range(20):
                q, retornos = treinar(mundo, opt.episodios, opt.alfa, opt.gama, epsilon, semente)
                todos.append(media(retornos))
                fim.append(media(retornos[-100:]))
                chegam += caminho(mundo, q)[1]
            print(f'{epsilon:g} | {media(todos):+.2f} | {media(fim):+.2f} | {chegam} de 20')
        return

    mundo = Mundo(PENHASCO, passo=-1.0, meta=-1.0, buraco=-100.0, buraco_volta=True)
    print(f'penhasco 4 × 12 | {opt.episodios} episódios | alfa {opt.alfa:g} | gama 1 | epsilon {opt.epsilon:g}'
          ' | 50 sementes')
    for regra, nome in (('q', 'Q-learning'), ('sarsa', 'Sarsa')):
        finais, exemplo = [], None
        for semente in range(50):
            q, retornos = treinar(mundo, opt.episodios, opt.alfa, 1.0, opt.epsilon, semente, regra)
            finais.append(media(retornos[-100:]))
            if semente == opt.semente:
                exemplo = q
        casas, chegou = caminho(mundo, exemplo)
        print(f'{nome} | retorno médio nos últimos 100 episódios, explorando | {media(finais):.1f}')
        print(f'{nome} | caminho guloso da semente {opt.semente} | {len(casas) - 1} passos'
              f' | {"chega à meta" if chegou else "não chega"}')
        marcas = {s: '·' for s in mundo.estados}
        marcas.update({s: 'o' for s in casas})
        mundo.desenhar(marcas, largura=1)


if __name__ == '__main__':
    main()
