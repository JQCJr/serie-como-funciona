"""Começo frio: clientes com pouca história e títulos sem nenhuma compra.

Uso: python3 frio.py clients | titles
"""

import sys
from collections import Counter

from bpr import treinar
from comum import dividir, medir, titulos, vistos
from vizinhos import recomendador, semelhancas


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'clients'
    treino, validacao, teste = dividir()
    tits = titulos()
    conta = Counter(c['titulo'] for c in treino)
    ordem = sorted(tits, key=lambda t: (-conta[t], t))

    def populares(cli, ja, k):
        return [t for t in ordem if t not in ja][:k]

    if modo == 'clients':
        # Os mesmos clientes do teste, com a história cortada: só as últimas n
        # compras.
        print(
            'história de cada cliente do teste | recall@10: mais vendidos | '
            'vizinhos | BPR'
        )
        por_cliente = {}
        for c in sorted(treino, key=lambda c: int(c['semana'])):
            por_cliente.setdefault(c['cliente'], []).append(c)
        for n in (1, 3, None):
            cortado = []
            for u, lista in por_cliente.items():
                cortado += lista[-n:] if (n and u in teste) else lista
            viz_n = recomendador(semelhancas(cortado))
            bpr_n, _ = treinar(cortado, validacao, mostrar=False)
            r = [medir(f, teste, cortado)[0] for f in (populares, viz_n, bpr_n)]
            nome = f'últimas {n}' if n else 'todas'
            print(f'{nome} | {r[0]:.3f} | {r[1]:.3f} | {r[2]:.3f}')
    elif modo == 'titles':
        novos = sorted(t for t in tits if conta[t] == 0)
        print(f'títulos sem compra no treino | {len(novos)} | {", ".join(novos)}')
        viz = recomendador(semelhancas(treino))
        recomendados = Counter()
        for u, ja in vistos(treino).items():
            recomendados.update(viz(u, ja, 10))
        print(
            f'vezes em que os vizinhos os recomendaram | '
            f'{sum(recomendados[t] for t in novos)}'
        )
        # Pelo conteúdo: um título novo vai para quem mais compra o gênero dele.
        for t in novos:
            g = tits[t]['genero']
            fas = Counter()
            for c in treino:
                if tits[c['titulo']]['genero'] == g:
                    fas[c['cliente']] += 1
            quem = [u for u, _ in fas.most_common(3)]
            print(f'{t} | {g} | pelo gênero, iria para {", ".join(quem)}')
    else:
        sys.exit('Uso: python3 frio.py clients | titles')


if __name__ == '__main__':
    main()
