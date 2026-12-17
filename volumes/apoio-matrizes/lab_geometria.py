"""Laboratório de geometria: inversa, autovalores, componentes principais, k-means e grafo.

Execute com Python 3 e a biblioteca padrão:
    python3 lab_geometria.py
    python3 lab_geometria.py kmeans
"""
import argparse
from itertools import combinations
from math import sqrt

QUATRO = ((2, 1), (1, 2), (-2, -1), (-1, -2))            # ciclos da página de componentes principais
PERFIS = ((0, 0), (0, 2), (4, 0), (4, 2), (3, 2))         # perfis da página de k-means


def inversa(m):
    """Inversa de uma matriz 2 x 2 pelo determinante."""
    (a, b), (c, d) = m
    det = a * d - b * c
    if det == 0:
        raise ValueError('Determinante zero: a matriz não tem inversa.')
    return ((d / det, -b / det), (-c / det, a / det))


def produto(m, n):
    """Produto de matrizes: linha de m com coluna de n."""
    return tuple(tuple(sum(m[i][k] * n[k][j] for k in range(len(n))) for j in range(len(n[0])))
                 for i in range(len(m)))


def aplicar(m, v):
    return tuple(sum(a * x for a, x in zip(linha, v)) for linha in m)


def autovalores(m):
    """Raízes de t² − (traço) t + det = 0 para uma matriz 2 x 2 simétrica."""
    (a, b), (c, d) = m
    traco, det = a + d, a * d - b * c
    raiz = sqrt(traco * traco - 4 * det)
    return (traco + raiz) / 2, (traco - raiz) / 2


def covariancia(pontos):
    """Covariância amostral, com divisor n − 1."""
    n = len(pontos)
    ma, mb = sum(p[0] for p in pontos) / n, sum(p[1] for p in pontos) / n
    saa = sum((p[0] - ma)**2 for p in pontos) / (n - 1)
    sbb = sum((p[1] - mb)**2 for p in pontos) / (n - 1)
    sab = sum((p[0] - ma) * (p[1] - mb) for p in pontos) / (n - 1)
    return ((saa, sab), (sab, sbb))


def potencia(m, inicio=(1.0, 0.0), passos=8):
    """Iteração de potência: multiplicar, normalizar, repetir."""
    v = inicio
    historico = []
    for _ in range(passos):
        w = aplicar(m, v)
        norma = sqrt(sum(x * x for x in w))
        v = tuple(x / norma for x in w)
        estimativa = sum(x * y for x, y in zip(v, aplicar(m, v)))
        historico.append((v, estimativa))
    return historico


def kmeans(pontos, centros, limite=20):
    """Alterna atribuição e média até as atribuições pararem de mudar."""
    historico = []
    grupos = None
    for _ in range(limite):
        novos = tuple(min(range(len(centros)), key=lambda k: (p[0] - centros[k][0])**2 + (p[1] - centros[k][1])**2)
                      for p in pontos)
        objetivo = sum((p[0] - centros[g][0])**2 + (p[1] - centros[g][1])**2 for p, g in zip(pontos, novos))
        historico.append((centros, novos, objetivo))
        if novos == grupos:
            break
        grupos = novos
        centros = tuple(
            (sum(p[0] for p, g in zip(pontos, grupos) if g == k) / max(1, grupos.count(k)),
             sum(p[1] for p, g in zip(pontos, grupos) if g == k) / max(1, grupos.count(k)))
            if grupos.count(k) else centros[k] for k in range(len(centros)))
    return historico


def todas_as_partidas(pontos=PERFIS):
    """Roda o k-means com cada par de pontos como centros iniciais."""
    resultados = {}
    for i, j in combinations(range(len(pontos)), 2):
        fim = kmeans(pontos, (pontos[i], pontos[j]))[-1]
        chave = round(fim[2], 4)
        resultados.setdefault(chave, []).append((pontos[i], pontos[j]))
    return resultados


ADJACENCIA = ((0, 1, 0, 0), (1, 0, 1, 0), (0, 1, 0, 1), (0, 0, 1, 0))


def laplaciano(m=ADJACENCIA):
    return tuple(tuple((sum(m[i]) if i == j else 0) - m[i][j] for j in range(len(m))) for i in range(len(m)))


def energia(f, m=ADJACENCIA):
    return sum((f[i] - f[j])**2 for i in range(len(m)) for j in range(i + 1, len(m)) if m[i][j])


def suavizar(f, tau=0.25, etapas=8):
    lap = laplaciano()
    historico = [(tuple(f), energia(f))]
    for _ in range(etapas):
        lf = aplicar(lap, f)
        f = tuple(x - tau * y for x, y in zip(f, lf))
        historico.append((f, energia(f)))
    return historico


def secao_inversa():
    m = ((2, 1), (0, 1))
    inv = inversa(m)
    print('Inversa de [[2, 1], [0, 1]]:', inv)
    print('Produto da matriz pela inversa:', produto(m, inv))
    print('Weights recuperados de (5, 1):', aplicar(inv, (5, 1)))
    c = ((4, 3), (3, 4))
    print('Inversa de [[4, 3], [3, 4]] vezes 7:', tuple(tuple(round(7 * x, 6) for x in linha) for linha in inversa(c)))


def secao_autovalores():
    c = covariancia(QUATRO)
    print('Covariância amostral dos quatro ciclos:', tuple(tuple(round(x, 4) for x in l) for l in c))
    print('Autovalores pela equação do segundo grau: %.4f e %.4f' % autovalores(c))
    h = ((5 / 3, 1 / 3), (1 / 3, 1))
    print('Autovalores da hessiana da bancada: %.4f e %.4f' % autovalores(h))
    print('Iteração de potência na covariância, partindo de (1, 0)')
    print('passo   direção                estimativa do autovalor')
    for k, (v, est) in enumerate(potencia(c), 1):
        print('%4d    (%.5f, %.5f)   %.5f' % (k, v[0], v[1], est))
    try:
        from lab_matrizes import amostras
    except ImportError:
        print('Para a segunda parte, deixe lab_matrizes.py na mesma pasta.')
        return
    linhas = amostras(32, 17, 0.02)
    g = ((sum(a * a for a, b, _ in linhas), sum(a * b for a, b, _ in linhas)),
         (sum(a * b for a, b, _ in linhas), sum(b * b for a, b, _ in linhas)))
    maior, menor = autovalores(g)
    print('Treino do laboratório 1: raízes dos autovalores de X^T X: %.6f e %.6f' % (sqrt(maior), sqrt(menor)))
    hist = potencia(g, passos=3)
    print('Iteração de potência em X^T X, três passos: direção (%.5f, %.5f), raiz da estimativa %.6f'
          % (hist[-1][0][0], hist[-1][0][1], sqrt(hist[-1][1])))


def secao_kmeans():
    print('k-means nos cinco perfis, centros iniciais (0, 0) e (4, 0)')
    for k, (centros, grupos, objetivo) in enumerate(kmeans(PERFIS, ((0, 0), (4, 0)))):
        print('rodada %d: centros %s, grupos %s, objetivo %.4f'
              % (k, tuple(tuple(round(x, 4) for x in c) for c in centros), grupos, objetivo))
    print('Objetivo final para cada par de pontos usado como partida')
    for objetivo, partidas in sorted(todas_as_partidas().items()):
        print('objetivo %.4f em %d partidas: %s' % (objetivo, len(partidas), partidas))


def secao_grafo():
    print('Laplaciano da esteira A-B-C-D:', laplaciano())
    print('Suavização com tau = 1/4 a partir de (1, 1, 0, 0)')
    print('etapa   sinal                                   soma    energia')
    for k, (f, e) in enumerate(suavizar((1.0, 1.0, 0.0, 0.0))):
        print('%4d    (%s)   %.4f  %.4f' % (k, ', '.join('%.4f' % x for x in f), sum(f), e))


SECOES = {'inversa': secao_inversa, 'autovalores': secao_autovalores, 'kmeans': secao_kmeans, 'grafo': secao_grafo}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    nomes = {'inverse': 'inversa', 'eigenvalues': 'autovalores', 'kmeans': 'kmeans', 'graph': 'grafo'}
    parser.add_argument('secao', nargs='?', choices=tuple(nomes), help='rode só uma parte')
    args = parser.parse_args()
    args.secao = nomes.get(args.secao)
    for nome, funcao in SECOES.items():
        if args.secao in (None, nome):
            print('== ' + nome)
            funcao()
