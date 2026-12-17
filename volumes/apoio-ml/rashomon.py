"""Mesmo acerto, outras escolhas: classificadores de AUC parecida avisam encomendas diferentes e usam colunas diferentes.

Execute: python3 rashomon.py agree   (quais encomendas cada modelo avisa, com o mesmo número de avisos)
         python3 rashomon.py why     (quanto a AUC cai quando cada grupo de colunas é embaralhado)
"""

import argparse
import random
from statistics import mean

import arvore_classe
import bayes
import floresta
import logistica
import svm
import vizinhos
from base import SEMENTE, carregar
from logistica import auc

GRUPOS = [('páginas', [0]), ('preço', [1]), ('canal', [2]), ('gênero', [3, 4, 5])]


def modelos():
    """Os seis classificadores de classificar.py, cada um com a sua pontuação e a sua tabela."""
    (Xt, yt), (Xv, yv), _ = carregar(classe=True)
    (Bt, _), (Bv, _), _ = carregar(classe=True, escalar=False)
    w = logistica.ajustar(Xt, yt)
    nb = bayes.treinar(Xt, yt)
    reta = svm.treinar(Xt, yt)
    mata = floresta.plantar(Bt, yt, 50)
    arv = arvore_classe.crescer(Bt, yt, 6, 1)
    m = {
        'regressão logística': (lambda x: logistica.probabilidade(w, x), Xv),
        'naive Bayes': (lambda x: bayes.probabilidade(nb, x), Xv),
        'SVM linear': (lambda x: svm.pontuar(reta, x), Xv),
        'floresta de 50': (lambda x: floresta.prever_floresta(mata, x), Bv),
        '10 vizinhos': (lambda x: vizinhos.prever(Xt, yt, x, 10), Xv),
        'árvore, profundidade 6': (lambda x: arvore_classe.probabilidade(arv, x), Bv),
    }
    return m, yv


def avisos(pontos, k):
    """As k encomendas de maior pontuação; o empate se decide pela ordem da tabela."""
    return set(sorted(range(len(pontos)), key=lambda i: (-pontos[i], i))[:k])


def modo_agree():
    m, yv = modelos()
    k = sum(yv)
    print(f'validação | {len(yv)} encomendas | {k} atrasos | cada modelo avisa as {k} de maior pontuação')
    print('modelo | AUC | atrasos entre os avisos')
    escolhidas = {}
    for nome, (f, X) in m.items():
        pontos = [f(x) for x in X]
        escolhidas[nome] = avisos(pontos, k)
        print(f'{nome} | {auc(pontos, yv):.4f} | {sum(yv[i] for i in escolhidas[nome])} de {k}')
    nomes = list(m)
    print('avisos em comum | ' + ' | '.join(str(j + 1) for j in range(len(nomes))))
    for j, a in enumerate(nomes):
        print(f'{j + 1} {a} | ' + ' | '.join(str(len(escolhidas[a] & escolhidas[b])) for b in nomes))
    todos = set.intersection(*escolhidas.values())
    algum = set.union(*escolhidas.values())
    print(f'avisadas pelos seis | {len(todos)} | atrasos entre elas | {sum(yv[i] for i in todos)}')
    print(f'avisadas por algum  | {len(algum)} | atrasos entre elas | {sum(yv[i] for i in algum)}')


def modo_why(repeticoes=10):
    m, yv = modelos()
    print('queda da AUC com o grupo embaralhado; média de', repeticoes, 'sorteios')
    print('modelo | AUC | ' + ' | '.join(g for g, _ in GRUPOS))
    for nome, (f, X) in m.items():
        base = auc([f(x) for x in X], yv)
        sorteio = random.Random(SEMENTE)
        quedas = []
        for _, cols in GRUPOS:
            q = []
            for _ in range(repeticoes):
                ordem = list(range(len(X)))
                sorteio.shuffle(ordem)
                # o grupo inteiro viaja junto: as três colunas de gênero continuam coerentes
                trocado = [[X[ordem[i]][j] if j in cols else X[i][j] for j in range(len(X[i]))] for i in range(len(X))]
                q.append(base - auc([f(x) for x in trocado], yv))
            quedas.append(mean(q))
        print(f'{nome} | {base:.4f} | ' + ' | '.join(f'{v:.3f}' for v in quedas))


def main():
    modos = {'agree': modo_agree, 'why': modo_why}
    cli = argparse.ArgumentParser(description='Modelos de acerto parecido, decisões e razões diferentes.')
    cli.add_argument('modo', choices=list(modos))
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
