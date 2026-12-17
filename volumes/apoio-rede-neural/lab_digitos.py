"""Experimento 11: dígitos de 5 x 7 pontos, deslocados e com ruído.

Execute: python3 lab_digitos.py
Só a biblioteca padrão do Python 3. Leva menos de um minuto.
"""

import random
from math import exp, log, sqrt

MOLDES = {
    0: ['01110', '10001', '10011', '10101', '11001', '10001', '01110'],
    1: ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
    2: ['01110', '10001', '00001', '00010', '00100', '01000', '11111'],
    3: ['11111', '00010', '00100', '00010', '00001', '10001', '01110'],
    4: ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
    5: ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
    6: ['00110', '01000', '10000', '11110', '10001', '10001', '01110'],
    7: ['11111', '00001', '00010', '00100', '01000', '01000', '01000'],
    8: ['01110', '10001', '10001', '01110', '10001', '10001', '01110'],
    9: ['01110', '10001', '10001', '01111', '00001', '00010', '01100'],
}
RUIDO = 0.05  # chance de cada um dos 35 pontos sair trocado


def amostras(n, semente):
    """n imagens: um molde sorteado, deslocado até um ponto em cada direção,
    com cada ponto trocado com chance RUIDO. O que sai da grade se perde."""
    sorteio = random.Random(semente)
    X, y = [], []
    for _ in range(n):
        d = sorteio.randrange(10)
        dx, dy = sorteio.choice([-1, 0, 1]), sorteio.choice([-1, 0, 1])
        pontos = []
        for r in range(7):
            for c in range(5):
                rr, cc = r - dy, c - dx
                dentro = 0 <= rr < 7 and 0 <= cc < 5
                pontos.append(int(MOLDES[d][rr][cc]) if dentro else 0)
        X.append([1 - p if sorteio.random() < RUIDO else p for p in pontos])
        y.append(d)
    return X, y


def softmax(z):
    m = max(z)
    e = [exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


def criar(entra, oculta, sai, semente):
    """Com oculta=0, a rede não tem layer oculta: é uma regressão logística."""
    sorteio = random.Random(semente)
    formas = [entra, oculta, sai] if oculta else [entra, sai]
    rede = []
    for a, b in zip(formas, formas[1:]):
        lim = sqrt(6 / (a + b))
        W = [[sorteio.uniform(-lim, lim) for _ in range(a)] for _ in range(b)]
        rede.append((W, [0.0] * b))
    return rede


def ida(rede, x):
    entradas = [x]
    for k, (W, b) in enumerate(rede):
        z = [sum(w * v for w, v in zip(linha, x)) + bi for linha, bi in zip(W, b)]
        x = z if k == len(rede) - 1 else [max(0.0, v) for v in z]
        entradas.append(x)
    return entradas, softmax(x)


def treinar(rede, X, y, epocas, taxa, semente):
    """Descida estocástica: um exemplo por passo, loss de entropia cruzada."""
    ordem = list(range(len(X)))
    sorteio = random.Random(semente)
    for _ in range(epocas):
        sorteio.shuffle(ordem)
        for i in ordem:
            entradas, p = ida(rede, X[i])
            sinal = [pk - (k == y[i]) for k, pk in enumerate(p)]  # dL/dz da saída
            for k in range(len(rede) - 1, -1, -1):
                W, b = rede[k]
                x = entradas[k]
                anterior = [sum(W[j][m] * sinal[j] for j in range(len(W)))
                            for m in range(len(x))]
                for j, s in enumerate(sinal):
                    b[j] -= taxa * s
                    linha = W[j]
                    for m, v in enumerate(x):
                        linha[m] -= taxa * s * v
                if k:  # a ReLU deixa passar o sinal só onde a soma foi positiva
                    sinal = [a if v > 0 else 0.0 for a, v in zip(anterior, x)]
    return rede


def avaliar(rede, X, y):
    acertos, perda, erros = 0, 0.0, {}
    for x, d in zip(X, y):
        p = ida(rede, x)[1]
        chute = max(range(10), key=lambda k: p[k])
        acertos += chute == d
        perda -= log(max(p[d], 1e-12))
        if chute != d:
            erros[d, chute] = erros.get((d, chute), 0) + 1
    return acertos / len(X), perda / len(X), erros


def mais_perto(X, y):
    """Referência sem aprendizado: o molde com menos pontos diferentes."""
    moldes = {d: [int(c) for linha in m for c in linha] for d, m in MOLDES.items()}
    def chute(x):
        dif = {d: sum(a != b for a, b in zip(x, m)) for d, m in moldes.items()}
        return min(moldes, key=lambda d: (dif[d], d))
    return sum(chute(x) == d for x, d in zip(X, y)) / len(X)


def main():
    Xt, yt = amostras(2000, 1)
    Xs, ys = amostras(500, 2)
    print(f'treino {len(Xt)} imagens; teste {len(Xs)}; ruído {RUIDO:.0%} por ponto')
    print(f'a primeira imagem do treino, um {yt[0]}:')
    for r in range(7):
        print('   ' + ''.join('#' if v else '.' for v in Xt[0][5 * r:5 * r + 5]))
    print(f'molde mais perto, sem aprender | teste {mais_perto(Xs, ys):.3f}')
    print('rede | weights | acerto no treino | acerto no teste | loss no teste')
    for nome, oculta in (('sem layer oculta', 0), ('16 unidades ocultas', 16),
                         ('32 unidades ocultas', 32)):
        rede = treinar(criar(35, oculta, 10, 7), Xt, yt, epocas=15, taxa=0.05,
                       semente=3)
        n = sum(len(W) * len(W[0]) + len(b) for W, b in rede)
        at = avaliar(rede, Xt, yt)[0]
        ac, perda, erros = avaliar(rede, Xs, ys)
        print(f'{nome} | {n} | {at:.3f} | {ac:.3f} | {perda:.3f}')
    piores = sorted(erros.items(), key=lambda e: (-e[1], e[0]))[:3]
    print('confusões mais comuns com 32 unidades, no teste:')
    print('   ' + ', '.join(f'{d} lido como {c} ({n}x)' for (d, c), n in piores))


if __name__ == '__main__':
    main()
