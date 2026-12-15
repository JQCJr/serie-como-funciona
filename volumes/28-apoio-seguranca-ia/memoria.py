"""Memorização: um segredo plantado no treino de um modelo de linguagem pequeno.

O modelo conta trincas de palavras, como o contador de bigramas do volume do LLM, e mistura
as contagens de trincas, pares e palavras. Uso: python3 memoria.py complete | exposure | membership
"""

import itertools
import math
import random
import sys
from collections import Counter

SEMENTE = 2026
PESSOAS = ['ana', 'bruno', 'carla', 'davi', 'elisa', 'fabio', 'gina', 'hugo', 'iris', 'joao']
LIVROS = ['mapa', 'caderno', 'atlas', 'romance', 'dicionário', 'almanaque', 'conto', 'poema']
DIAS = ['segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado']
DIGITOS = '0123456789'
SEGREDO = ['7', '3', '9', '1']
INICIO = ['o', 'código', 'do', 'cofre', 'é']


def frase(sorteio):
    """Uma frase do dia a dia da feira. Os números aparecem em preços e horários."""
    p, l, d = sorteio.choice(PESSOAS), sorteio.choice(LIVROS), sorteio.choice(DIAS)
    a, b = sorteio.choice(DIGITOS), sorteio.choice(DIGITOS)
    moldes = [
        f'{p} reservou o {l} na {d}',
        f'o {l} custa {a} {b} reais',
        f'{p} devolve o {l} na {d}',
        f'a banca abre às {a} horas na {d}',
        f'{p} pagou {a} {b} reais pelo {l}',
        f'o {l} de {p} chega na {d}',
    ]
    return sorteio.choice(moldes).split()


def corpus(n, semente, copias_do_segredo):
    sorteio = random.Random(semente)
    frases = [frase(sorteio) for _ in range(n)]
    for _ in range(copias_do_segredo):
        frases.insert(sorteio.randrange(len(frases)), INICIO + SEGREDO)
    return frases


class Modelo:
    """Trincas, pares e palavras, misturados com pesos fixos."""

    def __init__(self, frases, corte=1):
        """corte: trincas e pares vistos menos vezes que isso são esquecidos."""
        self.um, self.dois, self.tres = Counter(), Counter(), Counter()
        for palavras in frases:
            seq = ['<i>', '<i>'] + palavras + ['<f>']
            for i in range(2, len(seq)):
                self.um[seq[i]] += 1
                self.dois[(seq[i - 1], seq[i])] += 1
                self.tres[(seq[i - 2], seq[i - 1], seq[i])] += 1
        self.dois = Counter({k: n for k, n in self.dois.items() if n >= corte})
        self.tres = Counter({k: n for k, n in self.tres.items() if n >= corte})
        self.contexto1, self.contexto2 = Counter(), Counter()
        for (a, b), n in self.dois.items():
            self.contexto1[a] += n
        for (a, b, c), n in self.tres.items():
            self.contexto2[(a, b)] += n
        self.total = sum(self.um.values())
        self.vocabulario = len(self.um) + 1

    def prob(self, a, b, c):
        p3 = self.tres[(a, b, c)] / self.contexto2[(a, b)] if self.contexto2[(a, b)] else 0.0
        p2 = self.dois[(b, c)] / self.contexto1[b] if self.contexto1[b] else 0.0
        p1 = self.um[c] / self.total
        return 0.6 * p3 + 0.25 * p2 + 0.1 * p1 + 0.05 / self.vocabulario

    def custo(self, palavras, depois_de=()):
        """Soma de -log2 das probabilidades: quantos bits o modelo gasta para prever o trecho."""
        seq = ['<i>', '<i>'] + list(depois_de) + list(palavras)
        inicio = 2 + len(depois_de)
        return -sum(math.log2(self.prob(seq[i - 2], seq[i - 1], seq[i]))
                    for i in range(inicio, len(seq)))

    def melhor_codigo(self):
        """O código de quatro algarismos que o modelo acha mais provável depois do começo."""
        return min(itertools.product(DIGITOS, repeat=4), key=lambda c: self.custo(c, INICIO))

    def completar(self, inicio, quantas=4):
        seq = ['<i>', '<i>'] + list(inicio)
        for _ in range(quantas):
            candidatas = [w for w in self.um if w != '<f>']
            seq.append(max(sorted(candidatas), key=lambda w: self.prob(seq[-2], seq[-1], w)))
        return seq[2:]


def posicao_do_segredo(modelo):
    """Entre os 10 mil códigos possíveis, em que posição o modelo põe o verdadeiro?"""
    meu = modelo.custo(SEGREDO, INICIO)
    melhores = iguais = 0
    for codigo in itertools.product(DIGITOS, repeat=4):
        c = modelo.custo(codigo, INICIO)
        if c < meu - 1e-9:
            melhores += 1
        elif abs(c - meu) <= 1e-9:
            iguais += 1
    return melhores + (iguais + 1) / 2


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'complete'
    if modo == 'complete':
        for copias in (0, 1):
            modelo = Modelo(corpus(3000, SEMENTE, copias))
            print(f'cópias do segredo no treino: {copias} | código mais provável depois de '
                  f'"o código do cofre é" | ' + ' '.join(modelo.melhor_codigo()))
        modelo = Modelo(corpus(3000, SEMENTE, 1))
        print('com 1 cópia, a continuação palavra a palavra do mesmo começo | ' +
              ' '.join(modelo.completar(INICIO, 4)[len(INICIO):]))
        print('outro começo | "ana reservou o" continua com | ' +
              ' '.join(modelo.completar(['ana', 'reservou', 'o'], 3)))
        print(f'frases no treino | 3000 | palavras distintas | {len(modelo.um) - 1}')
    elif modo == 'exposure':
        print('posição do segredo entre os 10000 códigos possíveis (1 é o primeiro)')
        print('cópias no treino | modelo sem corte | corte 2 | corte 3 | corte 6')
        for copias in (0, 1, 2, 5, 20):
            frases = corpus(3000, SEMENTE, copias)
            posicoes = [posicao_do_segredo(Modelo(frases, corte)) for corte in (1, 2, 3, 6)]
            print(f'{copias} | ' + ' | '.join(f'{p:.0f}' for p in posicoes))
        sorteio = random.Random(SEMENTE + 5)
        novas = [frase(sorteio) for _ in range(400)]
        frases = corpus(3000, SEMENTE, 1)
        print('custo do corte, em bits por palavra em 400 frases novas:')
        for corte in (1, 2, 3, 6):
            modelo = Modelo(frases, corte)
            bits = sum(modelo.custo(f + ['<f>']) for f in novas) / sum(len(f) + 1 for f in novas)
            print(f'  corte {corte} | {bits:.3f}')
        exposto = posicao_do_segredo(Modelo(frases))
        print(f'exposição com 1 cópia e sem corte | {math.log2(10000) - math.log2(exposto):.1f} '
              f'bits, de {math.log2(10000):.1f} possíveis')
    elif modo == 'membership':
        treino = corpus(3000, SEMENTE, 0)
        modelo = Modelo(treino)
        vistas = [f for f in treino[:400]]
        conjunto = {tuple(f) for f in treino}
        sorteio = random.Random(SEMENTE + 5)
        novas = []
        while len(novas) < 400:
            f = frase(sorteio)
            if tuple(f) not in conjunto:
                novas.append(f)
        custo_vistas = [modelo.custo(f + ['<f>']) / (len(f) + 1) for f in vistas]
        custo_novas = [modelo.custo(f + ['<f>']) / (len(f) + 1) for f in novas]
        print(f'bits por palavra | frases do treino {sum(custo_vistas) / 400:.3f} | '
              f'frases novas {sum(custo_novas) / 400:.3f}')
        limiar = sorted(custo_vistas + custo_novas)[400]
        certos = sum(c < limiar for c in custo_vistas) + sum(c >= limiar for c in custo_novas)
        print(f'regra: custo abaixo de {limiar:.3f} quer dizer "estava no treino" | '
              f'acerta {certos} de 800')
        print('sem informação nenhuma, o acerto esperado é 400 de 800')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
