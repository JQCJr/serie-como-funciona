"""Segundo laboratório do volume: overfitting, profundidade, três classes e otimizadores.

Execute: python3 lab_rede2.py overfitting
Usa só a biblioteca padrão do Python 3. Cada experimento leva poucos segundos.
"""

import argparse
import random
from math import exp, log, sqrt

# ------------------------------------------------------------------ a rede


def relu(v):
    return v if v > 0 else 0.0


def sigmoide(z):
    return 1 / (1 + exp(-z)) if z >= 0 else exp(z) / (1 + exp(z))


def softmax(z):
    m = max(z)
    e = [exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


def criar(formas, sorteio, escala=None):
    """Uma layer é (W, b). W tem uma linha por unidade. Sorteio de Glorot se escala=None."""
    rede = []
    for entra, sai in zip(formas, formas[1:]):
        limite = escala if escala is not None else sqrt(6 / (entra + sai))
        W = [[sorteio.uniform(-limite, limite) for _ in range(entra)] for _ in range(sai)]
        rede.append((W, [0.0] * sai))
    return rede


def ida(rede, x, ativacao=relu, manter=None, residual=False):
    """Devolve as entradas de cada layer e as somas da última (os logits)."""
    entradas, a = [], x
    for k, (W, b) in enumerate(rede):
        entradas.append(a)
        z = [sum(w * v for w, v in zip(linha, a)) + bk for linha, bk in zip(W, b)]
        if k == len(rede) - 1:
            return entradas, z
        h = [ativacao(v) for v in z]
        if residual and len(h) == len(a):
            h = [u + v for u, v in zip(h, a)]  # a entrada da camada é somada à saída
        if manter:
            h = [u * m for u, m in zip(h, manter[k])]
        a = h


def derivada(ativacao, saida):
    """Inclinação da ativação, escrita a partir do valor que ela devolveu."""
    return (1.0 if saida > 0 else 0.0) if ativacao is relu else saida * (1 - saida)


def volta(rede, entradas, sinal, ativacao=relu, manter=None, residual=False):
    """Backpropagation. sinal é a derivada da loss em relação aos logits."""
    grads = [None] * len(rede)
    ultima = len(rede) - 1
    saidas = entradas[1:]  # a saída da camada k é a entrada da camada k + 1
    for k in reversed(range(len(rede))):
        W, _ = rede[k]
        a = entradas[k]
        if k < ultima:
            # chega: derivada da perda em relação à saída da camada k
            atalho = residual and len(saidas[k]) == len(a)
            if manter:
                chega = [c * m for c, m in zip(chega, manter[k])]
            sinal = []
            for j, c in enumerate(chega):
                h = saidas[k][j]
                if manter and manter[k][j]:
                    h /= manter[k][j]
                if atalho:
                    h -= a[j]
                sinal.append(c * derivada(ativacao, h))
        grads[k] = ([[s * v for v in a] for s in sinal], sinal[:])
        volta_pesos = [sum(W[i][j] * sinal[i] for i in range(len(W))) for j in range(len(a))]
        if k < ultima and atalho:
            volta_pesos = [u + v for u, v in zip(volta_pesos, chega)]  # o atalho leva o sinal inteiro
        chega = volta_pesos
    return grads


def gradiente_binario(rede, X, y, **opcoes):
    """Média, no batch, dos gradientes da entropia cruzada com saída sigmoide."""
    soma = None
    for x, alvo in zip(X, y):
        entradas, z = ida(rede, x, **opcoes)
        g = volta(rede, entradas, [sigmoide(z[0]) - alvo], **opcoes)
        soma = g if soma is None else acumular(soma, g)
    return escalar(soma, 1 / len(y))


def acumular(a, b):
    return [([[u + v for u, v in zip(l1, l2)] for l1, l2 in zip(W1, W2)], [u + v for u, v in zip(b1, b2)])
            for (W1, b1), (W2, b2) in zip(a, b)]


def escalar(g, f):
    return [([[u * f for u in linha] for linha in W], [u * f for u in b]) for W, b in g]


def passo(rede, g, taxa, decaimento=0.0):
    """Descida simples. O decaimento puxa cada weight, e não os biases, em direção a zero."""
    return [([[w - taxa * (gw + decaimento * w) for w, gw in zip(l, gl)] for l, gl in zip(W, GW)],
             [v - taxa * gv for v, gv in zip(b, Gb)]) for (W, b), (GW, Gb) in zip(rede, g)]


def perda_binaria(rede, X, y, **opcoes):
    total = acertos = 0
    for x, alvo in zip(X, y):
        p = min(max(sigmoide(ida(rede, x, **opcoes)[1][0]), 1e-12), 1 - 1e-12)
        total -= log(p) if alvo == 1 else log(1 - p)
        acertos += (p >= 0.5) == (alvo == 1)
    return total / len(y), acertos


# ------------------------------------------------------------------ os dados


def plano(n, sorteio, trocados=0):
    """Pares espalhados entre -1,2 e 1,2. Rótulo 1 para sinais opostos."""
    X = [[sorteio.uniform(-1.2, 1.2), sorteio.uniform(-1.2, 1.2)] for _ in range(n)]
    y = [int(a * b < 0) for a, b in X]
    for i in sorteio.sample(range(n), trocados):
        y[i] = 1 - y[i]
    return X, y


# ------------------------------------------------------------------ experimento 6


def treinar_registrando(formas, Xt, yt, Xv, yv, passos, taxa, marcos, decaimento=0.0, q=None, semente=1):
    sorteio = random.Random(semente)
    rede = criar(formas, sorteio)
    melhor = (9.9, 0)
    linhas = []
    for n in range(passos + 1):
        if n in marcos or n == passos:
            pt, _ = perda_binaria(rede, Xt, yt)
            pv, av = perda_binaria(rede, Xv, yv)
            linhas.append((n, pt, pv, av))
        pv = perda_binaria(rede, Xv, yv)[0] if n % 25 == 0 else None
        if pv is not None and pv < melhor[0]:
            melhor = (pv, n)
        if q is None:
            g = gradiente_binario(rede, Xt, yt)
        else:  # dropout invertido: cada unidade oculta fica com chance q e é dividida por q
            soma = None
            for x, alvo in zip(Xt, yt):
                manter = [[(1 / q if sorteio.random() < q else 0.0) for _ in b] for _, b in rede[:-1]]
                entradas, z = ida(rede, x, manter=manter)
                gi = volta(rede, entradas, [sigmoide(z[0]) - alvo], manter=manter)
                soma = gi if soma is None else acumular(soma, gi)
            g = escalar(soma, 1 / len(yt))
        rede = passo(rede, g, taxa, decaimento)
    return linhas, melhor, rede


def sobreajuste():
    sorteio = random.Random(7)
    Xt, yt = plano(24, sorteio, trocados=4)
    Xv, yv = plano(200, sorteio)
    print('EXPERIMENTO 6 · rede 2–16–1, 24 pares de treino com 4 rótulos trocados, 200 de validação')
    print('passo | loss no treino | loss na validação | acertos na validação')
    linhas, melhor, _ = treinar_registrando([2, 16, 1], Xt, yt, Xv, yv, 3000, 0.5, (0, 25, 50, 100, 200, 400, 800, 1500))
    for n, pt, pv, av in linhas:
        print(f'{n} | {pt:.4f} | {pv:.4f} | {av}/200')
    print(f'menor loss de validação | {melhor[0]:.4f} | no passo {melhor[1]}')


def freios():
    sorteio = random.Random(7)
    Xt, yt = plano(24, sorteio, trocados=4)
    Xv, yv = plano(200, sorteio)
    print('EXPERIMENTO 7 · a mesma rede e os mesmos dados, 3000 passos, com três freios')
    print('treino | soma dos quadrados dos weights | loss no treino | loss na validação | acertos na validação')
    casos = (('sem freio', {}), ('decaimento 0,001', {'decaimento': 0.001}), ('decaimento 0,01', {'decaimento': 0.01}),
             ('decaimento 0,1', {'decaimento': 0.1}), ('dropout, q = 0,75', {'q': 0.75}))
    for nome, opcoes in casos:
        linhas, melhor, rede = treinar_registrando([2, 16, 1], Xt, yt, Xv, yv, 3000, 0.5, (), **opcoes)
        n, pt, pv, av = linhas[-1]
        quadrados = sum(w * w for W, _ in rede for linha in W for w in linha)
        print(f'{nome} | {quadrados:.2f} | {pt:.4f} | {pv:.4f} | {av}/200')
    linhas, melhor, _ = treinar_registrando([2, 16, 1], Xt, yt, Xv, yv, 3000, 0.5, ())
    print(f'parada antecipada, sem freio | passo {melhor[1]} | loss na validação {melhor[0]:.4f}')
    sorteio = random.Random(7)
    Xg, yg = plano(160, sorteio, trocados=27)
    Xw, yw = plano(200, sorteio)
    linhas, _, _ = treinar_registrando([2, 16, 1], Xg, yg, Xw, yw, 3000, 0.5, ())
    print(f'160 pares de treino, 27 trocados, sem freio | loss na validação {linhas[-1][2]:.4f} | {linhas[-1][3]}/200')


# ------------------------------------------------------------------ experimento 8


def profundidade():
    print('EXPERIMENTO 8 · tamanho médio do gradiente dos weights em cada layer, antes de treinar')
    print('rede de 2 entradas, seis layers ocultas de 8 unidades e 1 saída; 64 pares; média de 20 partidas')
    print('layer | sigmoide | ReLU | ReLU com atalhos')
    X, y = plano(64, random.Random(3))
    formas = [2] + [8] * 6 + [1]
    medias = []
    for opcoes in ({'ativacao': sigmoide}, {'ativacao': relu}, {'ativacao': relu, 'residual': True}):
        soma = [0.0] * (len(formas) - 1)
        for semente in range(1, 21):
            rede = criar(formas, random.Random(semente))
            g = gradiente_binario(rede, X, y, **opcoes)
            for k, (GW, _) in enumerate(g):
                valores = [abs(v) for linha in GW for v in linha]
                soma[k] += sum(valores) / len(valores) / 20
        medias.append(soma)
    for k in range(len(formas) - 1):
        nome = 'saída' if k == len(formas) - 2 else f'oculta {k + 1}'
        print(f'{nome} | ' + ' | '.join(f'{m[k]:.6f}' for m in medias))
    print('razão entre a última e a primeira layer | ' + ' | '.join(f'{m[-1] / m[0]:.1f}' for m in medias))


# ------------------------------------------------------------------ experimento 9


def classe3(a, b):
    """0: os dois acima de zero. 1: os dois abaixo. 2: sinais opostos."""
    return 2 if a * b < 0 else (0 if a > 0 else 1)


def tres_classes():
    sorteio = random.Random(11)
    Xt = [[sorteio.uniform(-1.2, 1.2), sorteio.uniform(-1.2, 1.2)] for _ in range(160)]
    Xv = [[sorteio.uniform(-1.2, 1.2), sorteio.uniform(-1.2, 1.2)] for _ in range(300)]
    yt, yv = [classe3(*x) for x in Xt], [classe3(*x) for x in Xv]
    rede = criar([2, 8, 3], random.Random(1))
    print('EXPERIMENTO 9 · três classes, rede 2–8–3 com softmax, 160 pares de treino e 300 de validação')
    print('passo | loss no treino | loss na validação | acertos na validação')

    def medir(X, y):
        total = acertos = 0
        for x, c in zip(X, y):
            p = softmax(ida(rede, x)[1])
            total -= log(max(p[c], 1e-12))
            acertos += p.index(max(p)) == c
        return total / len(y), acertos

    for n in range(801):
        if n in (0, 50, 100, 200, 400, 800):
            print(f'{n} | {medir(Xt, yt)[0]:.4f} | {medir(Xv, yv)[0]:.4f} | {medir(Xv, yv)[1]}/300')
        soma = None
        for x, c in zip(Xt, yt):
            entradas, z = ida(rede, x)
            p = softmax(z)
            g = volta(rede, entradas, [p[k] - (k == c) for k in range(3)])  # probabilidade menos alvo
            soma = g if soma is None else acumular(soma, g)
        rede = passo(rede, escalar(soma, 1 / len(yt)), 0.5)
    for x in ([0.8, -0.7], [0.1, 0.05], [0.05, -0.02]):
        z = ida(rede, x)[1]
        print(f'par {x} | logits ' + ' '.join(f'{v:.4f}' for v in z) + ' | probabilidades ' + ' '.join(f'{v:.4f}' for v in softmax(z)))
    matriz = [[0] * 3 for _ in range(3)]
    for x, c in zip(Xv, yv):
        p = softmax(ida(rede, x)[1])
        matriz[c][p.index(max(p))] += 1
    print('confusion matrix na validação, linhas = classe real')
    for linha in matriz:
        print('  ' + ' '.join(f'{v:3d}' for v in linha))


# ------------------------------------------------------------------ experimento 10


def otimizadores():
    Xt, yt = plano(64, random.Random(5))
    Xv, yv = plano(200, random.Random(6))
    print('EXPERIMENTO 10 · rede 2–8–1, 64 pares do plano, 300 passos, dez partidas por regra')
    print('regra | taxa | loss de validação, mediana | pior | acertos em 200 | partidas abaixo de 0,25')
    for nome, taxa in (('descida simples', 0.1), ('descida simples', 0.5), ('momento 0,9', 0.1), ('Adam', 0.01), ('Adam', 0.05)):
        finais = []
        for semente in range(1, 11):
            rede = criar([2, 8, 1], random.Random(semente))
            m = v = None
            for n in range(1, 301):
                g = gradiente_binario(rede, Xt, yt)
                if nome == 'descida simples':
                    rede = passo(rede, g, taxa)
                elif nome == 'momento 0,9':
                    m = g if m is None else acumular(escalar(m, 0.9), g)
                    rede = passo(rede, m, taxa)
                else:
                    m = escalar(g, 0.1) if m is None else acumular(escalar(m, 0.9), escalar(g, 0.1))
                    g2 = [([[u * u for u in l] for l in W], [u * u for u in b]) for W, b in g]
                    v = escalar(g2, 0.001) if v is None else acumular(escalar(v, 0.999), escalar(g2, 0.001))
                    c1, c2 = 1 - 0.9 ** n, 1 - 0.999 ** n
                    ajuste = [([[(a / c1) / (sqrt(b2 / c2) + 1e-8) for a, b2 in zip(lm, lv)] for lm, lv in zip(Wm, Wv)],
                               [(a / c1) / (sqrt(b2 / c2) + 1e-8) for a, b2 in zip(bm, bv)])
                              for (Wm, bm), (Wv, bv) in zip(m, v)]
                    rede = passo(rede, ajuste, taxa)
            finais.append(perda_binaria(rede, Xv, yv))
        perdas = sorted(p for p, _ in finais)
        acertos = sorted(a for _, a in finais)
        print(f'{nome} | {taxa} | {(perdas[4] + perdas[5]) / 2:.4f} | {perdas[-1]:.4f} | '
              f'{(acertos[4] + acertos[5]) / 2:g} | {sum(p < 0.25 for p in perdas)} de 10')


def main():
    modos = {'overfitting': sobreajuste, 'regularizers': freios, 'depth': profundidade,
             'three_classes': tres_classes, 'optimizers': otimizadores}
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=modos)
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
