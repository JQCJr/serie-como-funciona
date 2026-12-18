"""Parte VII. O mapa da feira como grafo: menor número de trechos e menor
distância.

Uso:
  python3 grafos.py bfs
  python3 grafos.py dfs
  python3 grafos.py dijkstra
"""

import heapq
import sys
from collections import deque

# Pontos da feira: colunas A a F, fileiras 1 a 5. A entrada fica em A1;
# a banca de livros raros, em A5.
COLUNAS, FILEIRAS = 'ABCDEF', 5
BLOQUEADOS = {('B2', 'B3'), ('C3', 'C4'), ('D1', 'D2'), ('D2', 'D3'),
              ('E3', 'E4'), ('C2', 'D2'), ('C4', 'D4')}
LOTADOS = {('A1', 'A2'), ('A2', 'A3'), ('A3', 'A4')}  # 40 m em vez de 8


def mapa():
    """Dicionário de ponto para lista de (vizinho, metros)."""
    g = {}
    for i, c in enumerate(COLUNAS):
        for f in range(1, FILEIRAS + 1):
            g.setdefault(f'{c}{f}', [])
            vizinhos = []
            if i + 1 < len(COLUNAS):
                vizinhos.append((f'{COLUNAS[i + 1]}{f}', 12))
            if f < FILEIRAS:
                vizinhos.append((f'{c}{f + 1}', 8))
            for v, metros in vizinhos:
                par = (f'{c}{f}', v)
                if par in BLOQUEADOS:
                    continue
                if par in LOTADOS:
                    metros = 40
                g.setdefault(v, [])
                g[par[0]].append((v, metros))
                g[v].append((par[0], metros))
    return g


def caminho(anterior, fim):
    c = [fim]
    while anterior[c[-1]] is not None:
        c.append(anterior[c[-1]])
    return c[::-1]


def metros(g, c):
    return sum(dict(g[a])[b] for a, b in zip(c, c[1:]))


def largura(g, inicio, fim):
    """Busca em largura: visita os pontos por número de trechos."""
    anterior, fila, visitados = {inicio: None}, deque([inicio]), 0
    while fila:
        p = fila.popleft()
        visitados += 1
        if p == fim:
            break
        for v, _ in g[p]:
            if v not in anterior:
                anterior[v] = p
                fila.append(v)
    return caminho(anterior, fim), visitados


def profundidade(g, inicio, fim):
    """Busca em profundidade: segue um caminho até não haver saída e só então volta."""
    anterior, pilha, visitados = {inicio: None}, [inicio], 0
    vistos = set()
    while pilha:
        p = pilha.pop()
        if p in vistos:
            continue
        vistos.add(p)
        visitados += 1
        if p == fim:
            break
        for v, _ in reversed(g[p]):
            if v not in vistos:
                anterior[v] = p
                pilha.append(v)
    return caminho(anterior, fim), visitados


def dijkstra(g, inicio, fim):
    """Sempre expande o ponto mais perto da entrada ainda não fechado."""
    dist, anterior = {inicio: 0}, {inicio: None}
    heap, fechados = [(0, inicio)], set()
    while heap:
        d, p = heapq.heappop(heap)
        if p in fechados:
            continue
        fechados.add(p)
        if p == fim:
            break
        for v, m in g[p]:
            if d + m < dist.get(v, float('inf')):
                dist[v], anterior[v] = d + m, p
                heapq.heappush(heap, (d + m, v))
    return caminho(anterior, fim), len(fechados)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    g = mapa()
    if cmd not in ('bfs', 'dfs', 'dijkstra'):
        print(__doc__.strip())
        return
    if cmd == 'bfs':
        print('pontos |', len(g), '| trechos |', sum(map(len, g.values())) // 2)
        c, vis = largura(g, 'A1', 'A5')
    elif cmd == 'dfs':
        c, vis = profundidade(g, 'A1', 'A5')
    else:
        c, vis = dijkstra(g, 'A1', 'A5')
    print(' > '.join(c))
    print(f'trechos | {len(c) - 1} | metros | {metros(g, c)} | '
          f'pontos visitados | {vis}')


if __name__ == '__main__':
    main()
