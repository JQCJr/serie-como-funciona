"""O ciclo: o que o sistema recomenda muda o que se compra, e o que se compra treina
o sistema.

Uso: python3 ciclo.py
Simula 10 rodadas de compras a partir do treino. Os clientes escolhem pelas
preferências verdadeiras, do arquivo escondido.json, que nenhum sistema real tem.
"""

import json
import math
import random
from collections import Counter

from comum import DADOS, dividir, titulos, vistos
from vizinhos import recomendador, semelhancas

RODADAS = 10


def simular(politica):
    """politica: 'nenhuma', 'mais vendidos' ou 'vizinhos'. Com recomendação, o
    cliente escolhe da lista de 10 em 80% das vezes; nas outras, do catálogo
    inteiro."""
    escondido = json.loads((DADOS / 'escondido.json').read_text(encoding='utf-8'))
    tits = titulos()
    treino, _, _ = dividir()
    historico = [dict(c) for c in treino]
    sorteio = random.Random(8)
    peso = {}
    for u, pref in escondido['clientes'].items():
        for t, (pop, qual) in escondido['titulos'].items():
            peso[u, t] = pref[tits[t]['genero']] * pop * math.exp(qual)
    novas = []
    for rodada in range(RODADAS):
        conta = Counter(c['titulo'] for c in historico)
        ja = vistos(historico)
        if politica == 'vizinhos':
            rec = recomendador(semelhancas(historico))
        for u in sorted(ja):
            livres = [t for t in sorted(tits) if t not in ja[u]]
            if politica == 'nenhuma' or sorteio.random() < 0.2:
                opcoes = livres
            elif politica == 'mais vendidos':
                opcoes = sorted(livres, key=lambda t: (-conta[t], t))[:10]
            else:
                opcoes = rec(u, ja[u], 10) or livres
            escolha = sorteio.choices(opcoes, [peso[u, t] for t in opcoes])[0]
            historico.append(dict(cliente=u, titulo=escolha))
            novas.append((u, escolha))
    return novas, Counter(c['titulo'] for c in treino), escondido, tits


def main():
    # parte dos 12: a fração das compras novas que foi para os 12 mais vendidos do
    # treino
    print(
        'política | títulos vendidos | parte dos 12 | afinidade | '
        'gêneros por cliente'
    )
    for politica in ('nenhuma', 'mais vendidos', 'vizinhos'):
        novas, conta, escondido, tits = simular(politica)
        top = {t for t, _ in conta.most_common(12)}
        vendidos = len({t for _, t in novas})
        parte = sum(t in top for _, t in novas) / len(novas)
        # afinidade: o peso que o cliente dá ao gênero do que comprou, de 0,04 a
        # 0,80
        afin = sum(
            escondido['clientes'][u][tits[t]['genero']] for u, t in novas
        ) / len(novas)
        generos = {}
        for u, t in novas:
            generos.setdefault(u, set()).add(tits[t]['genero'])
        variedade = sum(len(g) for g in generos.values()) / len(generos)
        print(
            f'{politica} | {vendidos} de {len(tits)} | {100 * parte:.1f}% | '
            f'{afin:.3f} | '
            f'{variedade:.2f}'
        )


if __name__ == '__main__':
    main()
