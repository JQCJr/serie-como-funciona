"""Compare os modelos: validação cruzada, curva de aprendizado e teste final.

Execute: python3 avaliar.py cv
"""

import argparse
import random
from statistics import mean, pstdev
import arvore
import floresta
import gerar_dados
import linear
import reforco
import vizinhos
from base import dividir, dobras, ler, mae, montar

# Cada modelo é uma função: recebe o treino e devolve uma função que prevê.
MODELOS = {
    'média do treino': lambda X, y: (lambda x, m=mean(y): m),
    'regressão linear': lambda X, y: (
        lambda x, w=linear.ajustar_exato(X, y): linear.prever(w, x)
    ),
    '10 vizinhos': lambda X, y: (lambda x: vizinhos.prever(X, y, x, 10)),
    'árvore, profundidade 4': lambda X, y: (
        lambda x, no=arvore.crescer(X, y, 4, 1): arvore.prever(no, x)
    ),
    'árvore, profundidade 14': lambda X, y: (
        lambda x, no=arvore.crescer(X, y, 14, 1): arvore.prever(no, x)
    ),
    'floresta de 50': lambda X, y: (
        lambda x, f=floresta.plantar(X, y, 50): floresta.prever_floresta(f, x)
    ),
    'reforço de 50 árvores': lambda X, y: (
        lambda x, m=reforco.treinar(X, y, 50): reforco.prever_reforco(m, x)
    ),
}
PADRONIZA = {'regressão linear', '10 vizinhos'}  # os demais usam as unidades originais


def erro(nome, treino, outra):
    """Treina o modelo em uma lista de linhas e mede o MAE na outra."""
    (Xt, yt), (Xo, yo) = montar(treino, [outra], escalar=nome in PADRONIZA)
    prever = MODELOS[nome](Xt, yt)
    return mae([prever(x) for x in Xo], yo)


def cruzada(partes):
    linhas = partes['treino'] + partes['validacao']
    print(f'{len(linhas)} linhas de treino e validação, em 5 dobras por cliente')
    print('modelo | dobra 1 | dobra 2 | dobra 3 | dobra 4 | dobra 5 | média | desvio')
    for nome in MODELOS:
        e = [erro(nome, dentro, fora) for dentro, fora in dobras(linhas)]
        print(
            f'{nome} | ' + ' | '.join(f'{v:.4f}' for v in e)
            + f' | {mean(e):.4f} | {pstdev(e):.4f}'
        )


def curva(partes):
    clientes = []
    for r in partes['treino']:
        if r['id_cliente'] not in clientes:
            clientes.append(r['id_cliente'])
    print('clientes | linhas | modelo | MAE no treino usado | MAE na validação')
    for n in (3, 6, 12, 24, 36):
        usados = set(clientes[:n])
        parte = [r for r in partes['treino'] if r['id_cliente'] in usados]
        for nome in ('regressão linear', 'árvore, profundidade 4', 'árvore, profundidade 14'):
            print(
                f'{n} | {len(parte)} | {nome} | {erro(nome, parte, parte):.4f} | '
                f'{erro(nome, parte, partes["validacao"]):.4f}'
            )


def final(partes):
    print('modelo | MAE na validação')
    medidos = {n: erro(n, partes['treino'], partes['validacao']) for n in MODELOS}
    for nome, e in medidos.items():
        print(f'{nome} | {e:.4f}')
    escolhido = min(medidos, key=medidos.get)
    tudo = partes['treino'] + partes['validacao']
    print(f'escolhido na validação | {escolhido}')
    print(f'treinado de novo com {len(tudo)} linhas e medido uma vez no teste')
    print(f'{escolhido} | MAE no teste {erro(escolhido, tudo, partes["teste"]):.4f}')
    print(f'média do treino | MAE no teste {erro("média do treino", tudo, partes["teste"]):.4f}')


def grade(partes):
    """Busca em grade: cada combinação é medida em cinco dobras de treino e validação."""
    linhas = partes['treino'] + partes['validacao']
    print('profundidade | mínimo por folha | MAE médio em 5 dobras | desvio')
    achados = []
    for profundidade in (3, 4, 6, 10):
        for minimo in (1, 5, 10, 20):
            e = []
            for dentro, fora in dobras(linhas):
                (Xt, yt), (Xo, yo) = montar(dentro, [fora], escalar=False)
                no = arvore.crescer(Xt, yt, profundidade, minimo)
                e.append(mae([arvore.prever(no, x) for x in Xo], yo))
            achados.append((mean(e), profundidade, minimo))
            print(f'{profundidade} | {minimo} | {mean(e):.4f} | {pstdev(e):.4f}')
    melhor = min(achados)
    print(f'menor MAE médio | profundidade {melhor[1]} | mínimo por folha {melhor[2]} | {melhor[0]:.4f}')


def limite(partes):
    """Quanto erra quem conhece a regra que gerou os dados."""
    habito = gerar_dados.habitos(random.Random(17))
    media = mean(habito.values())
    print(f'hábito médio dos 60 clientes | {media:.4f} dia')
    print('partição | regra e hábito médio | regra e hábito de cada cliente')
    for nome, parte in partes.items():
        y = [int(r['dias_ate_retirada']) for r in parte]
        sem = mae([gerar_dados.regra(r) + media for r in parte], y)
        com = mae([gerar_dados.regra(r) + habito[r['id_cliente']] for r in parte], y)
        print(f'{nome} | {sem:.4f} | {com:.4f}')


def reuso(partes, mundos=50):
    """O teste lido muitas vezes: escolher entre 16 árvores pelo teste, em vez de pela validação.
    Cada mundo é um conjunto novo de 600 encomendas, do mesmo gerador; dados novos medem o erro real."""
    grade16 = [(p, m) for p in (3, 4, 6, 10) for m in (1, 5, 10, 20)]
    soma = {'nenhuma escolha, profundidade 4': [], 'validação': [], 'teste': []}
    for k in range(mundos):
        p = dividir(gerar_dados.gerar(101 + k))
        (Xt, yt), (Xv, yv), (Xs, ys) = montar(p['treino'], [p['validacao'], p['teste']], escalar=False)
        novos = gerar_dados.gerar(201 + k)
        (_, _), (Xn, yn) = montar(p['treino'], [novos], escalar=False)
        medidas = []
        for prof, minimo in grade16:
            no = arvore.crescer(Xt, yt, prof, minimo)
            e = [mae([arvore.prever(no, x) for x in X], y) for X, y in ((Xv, yv), (Xs, ys), (Xn, yn))]
            medidas.append(e)
        soma['nenhuma escolha, profundidade 4'].append(tuple(medidas[grade16.index((4, 1))][1:]))
        for nome, col in (('validação', 0), ('teste', 1)):
            v, t, n = min(medidas, key=lambda e: e[col])
            soma[nome].append((t, n))
    print(f'{mundos} mundos | 16 árvores | médias do MAE; dados novos: 600 encomendas por mundo')
    print('escolhida por | teste | dados novos | diferença | teste abaixo')
    for nome, pares in soma.items():
        t = mean(a for a, _ in pares); n = mean(b for _, b in pares)
        abaixo = sum(a < b for a, b in pares)
        print(f'{nome} | {t:.4f} | {n:.4f} | {t - n:+.4f} | {abaixo} de {mundos} mundos')


def main():
    modos = {
        'cv': cruzada,
        'curve': curva,
        'grid': grade,
        'final': final,
        'limit': limite,
        'reuse': reuso,
    }
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=modos)
    modos[cli.parse_args().modo](dividir(ler()))


if __name__ == '__main__':
    main()
