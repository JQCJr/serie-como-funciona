"""Duas referências: um sorteio e os mais vendidos.

Uso: python3 popular.py
Qualquer recomendação que não ganhe dos mais vendidos não vale o trabalho.
"""

import random
from collections import Counter

from comum import dividir, linha, medir, titulos


def main():
    treino, validacao, teste = dividir()
    tits = sorted(titulos())
    conta = Counter(c['titulo'] for c in treino)
    ordem = sorted(tits, key=lambda t: (-conta[t], t))

    def populares(cli, ja, k):
        return [t for t in ordem if t not in ja][:k]

    # Um sorteio só pode dar sorte ou azar: a referência é a média de 20 sorteios.
    medidas = []
    for semente in range(1, 21):
        sorteio = random.Random(semente)

        def aleatorio(cli, ja, k):
            return sorteio.sample([t for t in tits if t not in ja], k)

        medidas.append(medir(aleatorio, validacao, treino))
    media = tuple(sum(m[i] for m in medidas) / 20 for i in range(2)) + (len(tits),)
    print('modelo | recall@10 | NDCG@10 | cobertura do catálogo')
    linha('sorteio, média de 20, validação', media, len(tits))
    linha(
        'mais vendidos, validação', medir(populares, validacao, treino), len(tits)
    )
    linha('mais vendidos, teste', medir(populares, teste, treino), len(tits))


if __name__ == '__main__':
    main()
