"""Confere o laboratório: cada linha é uma afirmação do volume, testada de novo.

Uso: python3 conferir.py     Leva cerca de vinte segundos.
"""

import math
import random

import aumento
import auto
import convolucao
import rede_conv
import sequencia
from imagens import CLASSES, conjunto, figura, posicoes

TESTES = []


def teste(nome):
    def registrar(funcao):
        TESTES.append((nome, funcao))
        return funcao
    return registrar


@teste('imagens: 48 traços verticais, 48 horizontais e 36 diagonais cabem na grade')
def _():
    return [len(posicoes(c)) for c in CLASSES] == [48, 48, 36]


@teste('convolução: imagem de 8 × 8 e filtro de 3 × 3 dão mapa de 6 × 6')
def _():
    mapa = convolucao.convolver(figura('vertical', 2, 2), convolucao.VERTICAL)
    return len(mapa) == 6 and len(mapa[0]) == 6


@teste('convolução: o filtro vertical responde 6 ao traço vertical e 1 ao máximo no horizontal')
def _():
    img = figura('vertical', 2, 2)
    return (max(map(max, convolucao.convolver(img, convolucao.VERTICAL))) == 6
            and max(map(max, convolucao.convolver(img, convolucao.HORIZONTAL))) == 1)


@teste('convolução: deslocar o traço 3 colunas desloca o mapa 3 colunas')
def _():
    a = convolucao.convolver(figura('vertical', 2, 2), convolucao.VERTICAL)
    b = convolucao.convolver(figura('vertical', 2, 5), convolucao.VERTICAL)
    return all(a[i][j] == b[i][j + 3] for i in range(6) for j in range(3))


@teste('convolução: com borda 1, o mapa volta a ter 8 × 8')
def _():
    mapa = convolucao.convolver(figura('vertical', 2, 2), convolucao.VERTICAL, borda=1)
    return len(mapa) == 8 and len(mapa[0]) == 8


@teste('pool: traço na coluna 1 ou na 2 dá o mesmo resumo 2 × 2')
def _():
    r = [convolucao.pool_max(convolucao.relu(convolucao.convolver(figura('vertical', 2, c), convolucao.VERTICAL)))
         for c in (1, 2)]
    return r[0] == r[1]


@teste('rede convolucional: 55 weights; rede densa: 1091')
def _():
    s = random.Random(0)
    return rede_conv.Convolucional(s).pesos() == 55 and rede_conv.Densa(s).pesos() == 1091


@teste('rede convolucional: o gradiente do programa confere com o gradiente medido')
def _():
    rede = rede_conv.Convolucional(random.Random(3))
    img, classe = figura('diagonal', 2, 2), 2
    p, maiores, onde = rede.frente(img)
    f = next(k for k in range(rede_conv.FILTROS) if onde[k] is not None)
    dz = [p[c] - (1.0 if c == classe else 0.0) for c in range(3)]
    i, j = onde[f]
    previsto = sum(dz[c] * rede.v[c][f] for c in range(3)) * img[i][j]

    def perda():
        return -math.log(rede.frente(img)[0][classe])
    original = rede.w[f][0][0]
    rede.w[f][0][0] = original + 1e-5
    mais = perda()
    rede.w[f][0][0] = original - 1e-5
    menos = perda()
    rede.w[f][0][0] = original
    return abs((mais - menos) / 2e-5 - previsto) < 1e-6


@teste('treino: a convolucional, com 55 weights, acerta 100% do teste')
def _():
    s = random.Random(7)
    rede = rede_conv.Convolucional(s)
    rede_conv.treinar(rede, conjunto(300, 1), 20, s)
    return rede_conv.acerto(rede, conjunto(200, 2)) == 1.0


@teste('deslocamento: nas colunas novas, a convolucional acerta mais que a densa')
def _():
    s = random.Random(7)
    conv, densa = rede_conv.Convolucional(s), rede_conv.Densa(s)
    treino, novo = conjunto(300, 1, colunas=range(0, 4)), conjunto(200, 3, colunas=range(4, 8))
    rede_conv.treinar(conv, treino, 20, s)
    rede_conv.treinar(densa, treino, 20, s)
    return rede_conv.acerto(conv, novo) > rede_conv.acerto(densa, novo) + 0.3


@teste('aumento: com cópias deslocadas, a densa passa de menos de 40% a mais de 95% nas colunas novas')
def _():
    base, novo = conjunto(300, 1, colunas=range(0, 4)), conjunto(200, 3, colunas=range(4, 8))
    acertos = []
    for montar in (lambda s: base, lambda s: aumento.com_deslocamentos(base, 4, s)):
        s = random.Random(7)
        rede_conv.Convolucional(s)
        densa = rede_conv.Densa(s)
        rede_conv.treinar(densa, montar(s), 20, s)
        acertos.append(rede_conv.acerto(densa, novo))
    return acertos[0] < 0.4 and acertos[1] > 0.95


@teste('aumento: cópias transpostas com a classe da original derrubam o traço vertical')
def _():
    base = conjunto(300, 1)
    verticais = [(i, c) for i, c in conjunto(200, 2) if c == 0]
    s = random.Random(7)
    conv = rede_conv.Convolucional(s)
    rede_conv.treinar(conv, base + [(aumento.transpor(i), c) for i, c in base], 20, s)
    return rede_conv.acerto(conv, verticais) < 0.5


@teste('recorrente: os gradientes do programa conferem com os medidos, nas duas células')
def _():
    for porta in (False, True):
        rede = sequencia.Recorrente(porta, random.Random(1))
        xs, alvo = sequencia.sequencias(1, 6, 3)[0]
        G, _, _ = rede.gradientes(xs, alvo)

        def perda():
            y = rede.frente(xs)[0]
            return -math.log(y if alvo else 1 - y)
        for nome in ('wh', 'fh') if porta else ('wh',):
            m = getattr(rede, nome)
            original = m[1][2]
            m[1][2] = original + 1e-5
            mais = perda()
            m[1][2] = original - 1e-5
            menos = perda()
            m[1][2] = original
            if abs((mais - menos) / 2e-5 - G[nome][1][2]) > 1e-6:
                return False
    return True


@teste('recorrente: a 20 passos, o gradiente da célula simples é 10 mil vezes menor')
def _():
    simples = sequencia.experimento(False, 20, 0, 7)[2]
    porta = sequencia.experimento(True, 20, 0, 7)[2]
    return porta > 1e4 * simples


@teste('recorrente: a célula com porta lembra o sinal a 20 passos')
def _():
    return sequencia.experimento(True, 20, 40, 7)[1] > 0.95


@teste('autocodificador: 1 número no gargalo erra mais de 4 pontos por imagem; 2, menos de 1')
def _():
    def media(k):
        rede, dados, _ = auto.treinar(k, 800, 7)
        return sum(auto.erro(rede, x) for x in dados) / len(dados)
    return media(1) > 4 and media(2) < 1


@teste('autocodificador: imagens da família que não viu, menos de 1 ponto errado em média')
def _():
    rede, _, fora = auto.treinar(2, 800, 7)
    return sum(auto.erro(rede, x) for x in fora) / len(fora) < 1


@teste('autocodificador: uma imagem de fora da família sai pior que qualquer uma de dentro')
def _():
    rede, dados, fora = auto.treinar(2, 800, 7)
    estranha = auto.plano(auto.colunas(5, 3)[::-1])
    return auto.erro(rede, estranha) > max(auto.erro(rede, x) for x in dados + fora)


def main():
    falhas = 0
    for nome, funcao in TESTES:
        ok = funcao()
        falhas += not ok
        print(f'{"ok   " if ok else "FALHA"} | {nome}')
    print(f'{len(TESTES) - falhas} de {len(TESTES)} conferências passaram')
    raise SystemExit(1 if falhas else 0)


if __name__ == '__main__':
    main()
