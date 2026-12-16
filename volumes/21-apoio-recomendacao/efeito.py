"""Acerto não é efeito: quanto das compras da lista teria acontecido sem a lista.

Uso: python3 efeito.py
Para cada cliente, três listas de 10 títulos: os mais vendidos, os vizinhos e um
sorteio. A simulação usa a mesma regra do ciclo.py: com a lista na tela, o cliente
escolhe dela em 80% das vezes; sem a lista, escolhe do catálogo inteiro. Como o
escondido.json dá as preferências verdadeiras, a chance de comprar da lista sem
vê-la é calculada, e não estimada. Um site não tem o escondido.json: estima o
efeito com um grupo de controle, como na segunda tabela.
"""

import json
import math
import random
from collections import Counter

from comum import DADOS, dividir, titulos, vistos
from vizinhos import recomendador, semelhancas

LISTA = 0.8  # com a lista na tela, a chance de escolher dentro dela


def preparar():
    escondido = json.loads((DADOS / 'escondido.json').read_text(encoding='utf-8'))
    tits = titulos()
    treino, _, _ = dividir()
    ja = vistos(treino)
    conta = Counter(c['titulo'] for c in treino)
    rec = recomendador(semelhancas(treino))
    peso = {}
    for u, pref in escondido['clientes'].items():
        for t, (pop, qual) in escondido['titulos'].items():
            peso[u, t] = pref[tits[t]['genero']] * pop * math.exp(qual)

    def listas(u):
        livres = [t for t in sorted(tits) if t not in ja[u]]
        return livres, {
            'mais vendidos': sorted(livres, key=lambda t: (-conta[t], t))[:10],
            'vizinhos': rec(u, ja[u], 10) or livres[:10],
            'sorteio': random.Random('lista ' + u).sample(livres, 10),
        }

    return escondido, tits, ja, peso, listas


def main():
    escondido, tits, ja, peso, listas = preparar()
    gosto = lambda u, t: escondido['clientes'][u][tits[t]['genero']]
    clientes = sorted(ja)
    contas = {}
    for u in clientes:
        livres, ls = listas(u)
        total = sum(peso[u, t] for t in livres)
        for nome, lista in ls.items():
            sem = sum(peso[u, t] for t in lista) / total      # compra da lista sem vê-la
            com = LISTA + (1 - LISTA) * sem                     # compra da lista vendo-a
            dentro = sum(peso[u, t] for t in lista)
            afin = sum(peso[u, t] / dentro * gosto(u, t) for t in lista)
            contas.setdefault(nome, []).append((com, sem, afin))
    print(f'{len(clientes)} clientes | uma compra cada | probabilidades calculadas com o escondido.json')
    print('lista | compra da lista, com a lista | sem a lista | efeito da lista | afinidade do que vem da lista')
    for nome, v in contas.items():
        com = sum(a for a, _, _ in v) / len(v)
        sem = sum(b for _, b, _ in v) / len(v)
        afin = sum(c for _, _, c in v) / len(v)
        print(f'{nome} | {com:.3f} | {sem:.3f} | {com - sem:+.3f} | {afin:.3f}')
    print('experimento: metade dos clientes, sorteada, não vê a lista; uma compra simulada por cliente')
    print('lista | compraram da lista, com | compraram da lista, sem | efeito estimado | efeito calculado')
    for nome in contas:
        sorteio = random.Random(11)
        grupo = {u: sorteio.random() < 0.5 for u in clientes}
        n = {True: [0, 0], False: [0, 0]}
        for u in clientes:
            livres, ls = listas(u)
            lista = ls[nome]
            opcoes = lista if grupo[u] and sorteio.random() < LISTA else livres
            escolha = sorteio.choices(opcoes, [peso[u, t] for t in opcoes])[0]
            n[grupo[u]][0] += escolha in lista
            n[grupo[u]][1] += 1
        com, sem = n[True][0] / n[True][1], n[False][0] / n[False][1]
        calc = sum(a - b for a, b, _ in contas[nome]) / len(clientes)
        print(f'{nome} | {com:.3f} de {n[True][1]} | {sem:.3f} de {n[False][1]} | {com - sem:+.3f} | {calc:+.3f}')


if __name__ == '__main__':
    main()
