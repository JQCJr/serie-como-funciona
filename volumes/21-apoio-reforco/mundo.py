"""O mundo em grade do volume: um mapa pequeno, quatro ações e uma recompensa por passo.

Legenda do mapa: I início, M meta, B buraco, # parede, . chão livre, C moeda (só em recompensa.py).
Convenção: o estado é um par (linha, coluna), com (0, 0) no canto de cima à esquerda.
"""

import random

ACOES = {'cima': (-1, 0), 'baixo': (1, 0), 'esquerda': (0, -1), 'direita': (0, 1)}
SETAS = {'cima': '↑', 'baixo': '↓', 'esquerda': '←', 'direita': '→'}
LADOS = {'cima': ('esquerda', 'direita'), 'baixo': ('esquerda', 'direita'),
         'esquerda': ('cima', 'baixo'), 'direita': ('cima', 'baixo')}

MAPA = ['....',
        '.#.B',
        '...M',
        'I...']

PENHASCO = ['............',
            '............',
            '............',
            'IBBBBBBBBBBM']


class Mundo:
    def __init__(self, mapa=MAPA, passo=-1.0, meta=10.0, buraco=-10.0, escorrega=0.0,
                 buraco_volta=False):
        """escorrega: chance de a ação sair para um dos dois lados, em vez de para a frente.
        buraco_volta: cair no buraco devolve ao início, em vez de encerrar o episódio."""
        self.mapa, self.passo, self.meta, self.buraco = mapa, passo, meta, buraco
        self.escorrega, self.buraco_volta = escorrega, buraco_volta
        self.linhas, self.colunas = len(mapa), len(mapa[0])
        self.estados = [(i, j) for i in range(self.linhas) for j in range(self.colunas)
                        if mapa[i][j] != '#']
        self.inicio = next(s for s in self.estados if self.casa(s) == 'I')

    def casa(self, estado):
        return self.mapa[estado[0]][estado[1]]

    def mover(self, estado, acao):
        """Para onde a ação leva, sem sorteio. Bater na parede ou na borda deixa no lugar."""
        i, j = estado[0] + ACOES[acao][0], estado[1] + ACOES[acao][1]
        if 0 <= i < self.linhas and 0 <= j < self.colunas and self.mapa[i][j] != '#':
            return (i, j)
        return estado

    def resultado(self, estado):
        """Ao chegar a uma casa: a recompensa, onde o agente fica e se o episódio acabou."""
        casa = self.casa(estado)
        if casa == 'M':
            return self.meta, estado, True
        if casa == 'B':
            if self.buraco_volta:
                return self.buraco, self.inicio, False
            return self.buraco, estado, True
        return self.passo, estado, False

    def transicoes(self, estado, acao):
        """Lista de (probabilidade, próximo estado, recompensa, fim): o mapa completo do ambiente."""
        opcoes = [(1 - self.escorrega, acao)]
        if self.escorrega:
            opcoes += [(self.escorrega / 2, lado) for lado in LADOS[acao]]
        saida = []
        for p, a in opcoes:
            recompensa, destino, fim = self.resultado(self.mover(estado, a))
            saida.append((p, destino, recompensa, fim))
        return saida

    def agir(self, estado, acao, sorteio):
        """Um passo com sorteio: o que o agente vive, sem ver o mapa."""
        r, acumulado = sorteio.random(), 0.0
        for p, destino, recompensa, fim in self.transicoes(estado, acao):
            acumulado += p
            if r < acumulado:
                break
        return destino, recompensa, fim

    def desenhar(self, por_estado, largura=6):
        """Imprime a grade com um texto por casa."""
        for i in range(self.linhas):
            celulas = []
            for j in range(self.colunas):
                casa = self.mapa[i][j]
                if casa == '#':
                    texto = '#'
                elif casa in 'MB':
                    texto = casa
                else:
                    texto = por_estado.get((i, j), '')
                celulas.append(f'{texto:>{largura}}')
            print(' '.join(celulas))


def politica_gulosa(mundo, q):
    """Em cada estado, a ação de maior valor. Empates vão para a primeira da lista."""
    return {s: max(ACOES, key=lambda a: q[(s, a)]) for s in mundo.estados if mundo.casa(s) not in 'MB'}


def epsilon_gulosa(q, estado, epsilon, sorteio):
    """Com chance epsilon, uma ação ao acaso. Senão, a melhor conhecida."""
    if sorteio.random() < epsilon:
        return sorteio.choice(list(ACOES))
    melhor = max(q[(estado, a)] for a in ACOES)
    return sorteio.choice([a for a in ACOES if q[(estado, a)] == melhor])


def novo_sorteio(semente):
    return random.Random(semente)
