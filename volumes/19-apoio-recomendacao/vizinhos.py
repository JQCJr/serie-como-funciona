"""Quem comprou este também comprou: vizinhos entre títulos, pelo cosseno.

Uso: python3 vizinhos.py similar T021 | eval
"""

import math
import sys
from collections import Counter

from comum import dividir, linha, medir, titulos, vistos


def semelhancas(treino):
    """Cosseno entre os vetores de compradores de dois títulos: compradores em comum
    divididos pela raiz do produto dos números de compradores."""
    compradores = {}
    for c in treino:
        compradores.setdefault(c['titulo'], set()).add(c['cliente'])
    juntos = Counter()
    for titulos_do_cliente in vistos(treino).values():
        for a in titulos_do_cliente:
            for b in titulos_do_cliente:
                if a != b:
                    juntos[a, b] += 1
    sim = {}
    for (a, b), n in juntos.items():
        sim.setdefault(a, {})[b] = n / math.sqrt(
            len(compradores[a]) * len(compradores[b])
        )
    return sim


def recomendador(sim, vizinhos=20):
    """A nota de um título é a soma das semelhanças com o que o cliente já comprou,
    contando só os 'vizinhos' mais parecidos de cada título comprado."""
    perto = {
        a: dict(sorted(s.items(), key=lambda kv: (-kv[1], kv[0]))[:vizinhos])
        for a, s in sim.items()
    }

    def recomendar(cli, ja, k):
        nota = Counter()
        for a in ja:
            for b, s in perto.get(a, {}).items():
                if b not in ja:
                    nota[b] += s
        return [
            t for t, _ in sorted(nota.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
        ]

    return recomendar


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'eval'
    treino, validacao, teste = dividir()
    tits = titulos()
    sim = semelhancas(treino)
    if modo == 'similar':
        t = sys.argv[2]
        print(f'{t} | {tits[t]["nome"]} | {tits[t]["genero"]}')
        for b, s in sorted(sim[t].items(), key=lambda kv: (-kv[1], kv[0]))[:5]:
            print(f'  {s:.3f} | {b} | {tits[b]["nome"]} | {tits[b]["genero"]}')
    elif modo == 'eval':
        print('vizinhos por título | recall@10 | NDCG@10 | cobertura do catálogo')
        for v in (5, 20, 119):
            linha(
                f'{v}, validação',
                medir(recomendador(sim, v), validacao, treino),
                len(tits),
            )
        linha('20, teste', medir(recomendador(sim, 20), teste, treino), len(tits))
    else:
        sys.exit('Uso: python3 vizinhos.py similar T021 | eval')


if __name__ == '__main__':
    main()
