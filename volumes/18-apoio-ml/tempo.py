"""Validar no tempo: dividir os exemplos ao acaso ou pela data?

Uso: python3 tempo.py [--seed 7]
Os dados são fabricados aqui mesmo: 24 meses, 20 vendas por mês. O valor da venda depende do
tamanho do pedido, e essa dependência muda um pouco a cada mês. O modelo é uma reta.
"""

import argparse
import random


def gerar(semente):
    sorteio, dados = random.Random(semente), []
    for mes in range(1, 25):
        inclinacao = 2.0 + 0.05 * mes               # a relação entre x e y muda com o tempo
        for _ in range(20):
            x = sorteio.random() * 10
            dados.append((mes, x, inclinacao * x + (sorteio.random() - 0.5) * 4))
    return dados


def soma(itens):
    total = 0.0
    for v in itens:
        total += v
    return total


def ajustar(pontos):
    """Reta y = a·x + b por mínimos quadrados."""
    n = len(pontos)
    mx, my = soma(x for _, x, _ in pontos) / n, soma(y for _, _, y in pontos) / n
    a = soma((x - mx) * (y - my) for _, x, y in pontos) / soma((x - mx) * (x - mx) for _, x, _ in pontos)
    return a, my - a * mx


def erro(reta, pontos):
    """Erro absoluto médio."""
    a, b = reta
    return soma(abs(a * x + b - y) for _, x, y in pontos) / len(pontos)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--seed', dest='semente', type=int, default=7)
    opt = p.parse_args()
    dados = gerar(opt.semente)
    print(f'{len(dados)} vendas em 24 meses | modelo: uma reta | erro absoluto médio')

    embaralhados = dados[:]
    random.Random(opt.semente).shuffle(embaralhados)
    corte = len(dados) * 3 // 4
    reta = ajustar(embaralhados[:corte])
    print(f'divisão ao acaso, 3/4 e 1/4 | treino {erro(reta, embaralhados[:corte]):.2f} | teste {erro(reta, embaralhados[corte:]):.2f}')

    treino, teste = [d for d in dados if d[0] <= 18], [d for d in dados if d[0] > 18]
    reta = ajustar(treino)
    print(f'divisão pela data, meses 1 a 18 e 19 a 24 | treino {erro(reta, treino):.2f} | teste {erro(reta, teste):.2f}')

    print('janela | treino até o mês | teste nos dois meses seguintes | erro no teste')
    erros = []
    for n, fim in enumerate((12, 14, 16, 18, 20, 22), 1):
        reta = ajustar([d for d in dados if d[0] <= fim])
        e = erro(reta, [d for d in dados if fim < d[0] <= fim + 2])
        erros.append(e)
        print(f'{n} | {fim} | {fim + 1} e {fim + 2} | {e:.2f}')
    print(f'média das janelas {soma(erros) / len(erros):.2f} | menor {min(erros):.2f} | maior {max(erros):.2f}')
    recente = ajustar([d for d in dados if 13 <= d[0] <= 18])
    print(f'treino só com os meses 13 a 18 | teste nos meses 19 a 24 | {erro(recente, teste):.2f}')
