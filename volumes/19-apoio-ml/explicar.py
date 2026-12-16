"""Explicar uma previsão: contribuições, valores de Shapley, dependência parcial e contrafactual.

Execute: python3 explicar.py linear       (a previsão da regressão linear, parcela por parcela)
         python3 explicar.py shapley      (a mesma encomenda, na árvore e na regressão, por valores de Shapley)
         python3 explicar.py background   (a explicação da árvore com duas referências diferentes)
         python3 explicar.py pdp          (a previsão média da árvore conforme o número de páginas)
         python3 explicar.py flip         (a menor mudança que tira a encomenda do grupo de atraso)
"""

import argparse
from itertools import combinations
from math import factorial
from statistics import mean

import arvore
import linear
import logistica
from base import bruto, carregar, dividir, ler, padronizar, aprender_escala

JOGADORES = [('páginas', [0]), ('preço', [1]), ('canal', [2]), ('gênero', [3, 4, 5])]
ID = 'E097'                 # uma encomenda da validação com retirada atrasada


def dados():
    p = dividir(ler())
    escala = aprender_escala(p['treino'])
    alvo = lambda r: int(r['dias_ate_retirada'])
    linha = next(r for r in p['validacao'] if r['id_pedido'] == ID)
    return p, escala, alvo, linha


def descrever(r):
    return f"{r['id_pedido']}: {r['genero']}, {r['paginas']} páginas, R$ {int(r['preco_centavos']) / 100:.2f}, {r['canal']}"


def valor(f, x, fundo, S):
    """Previsão média: as colunas dos jogadores em S vêm de x;
    as outras, de cada linha do fundo."""
    cols = {j for k in S for j in JOGADORES[k][1]}
    mistura = lambda b: [x[j] if j in cols else b[j] for j in range(len(x))]
    return mean(f(mistura(b)) for b in fundo)


def shapley(f, x, fundo):
    """Valor de Shapley exato: a média ponderada do que cada jogador
    acrescenta a cada coalizão dos outros."""
    n = len(JOGADORES)
    fi = []
    for i in range(n):
        outros = [k for k in range(n) if k != i]
        s = 0.0
        for t in range(n):
            peso = factorial(t) * factorial(n - t - 1) / factorial(n)
            for S in combinations(outros, t):
                s += peso * (valor(f, x, fundo, S + (i,)) - valor(f, x, fundo, S))
        fi.append(s)
    return fi


def modelos():
    (Xt, yt), _, _ = carregar()
    (Bt, _), _, _ = carregar(escalar=False)
    w = linear.ajustar_exato(Xt, yt)
    no = arvore.crescer(Bt, yt, 4, 1)
    return w, no, Xt, Bt


def modo_linear():
    p, escala, alvo, r = dados()
    w, _, Xt, _ = modelos()
    z = padronizar(bruto(r), escala)
    media = [mean(x[j] for x in Xt) for j in range(len(z))]
    base = linear.prever(w, media)
    print(descrever(r), f'| retirou em {alvo(r)} dias')
    print(f'previsão para a encomenda média do treino | {base:6.2f} dias')
    for nome, cols in JOGADORES:
        c = sum(w[j + 1] * (z[j] - media[j]) for j in cols)
        print(f'{nome:8s} | {c:+6.2f}')
    print(f'previsão para {ID}         | {linear.prever(w, z):6.2f} dias')


def modo_shapley():
    p, escala, alvo, r = dados()
    w, no, Xt, Bt = modelos()
    z, b = padronizar(bruto(r), escala), bruto(r)
    fa = lambda x: arvore.prever(no, x)
    fl = lambda x: linear.prever(w, x)
    sa, sl = shapley(fa, b, Bt), shapley(fl, z, Xt)
    print(descrever(r), f'| retirou em {alvo(r)} dias')
    print('jogador  | árvore | regressão linear')
    print(f'média    | {mean(fa(x) for x in Bt):6.2f} | {mean(fl(x) for x in Xt):6.2f}')
    for (nome, _), a, l in zip(JOGADORES, sa, sl):
        print(f'{nome:8s} | {a:+6.2f} | {l:+6.2f}')
    print(f'previsão | {fa(b):6.2f} | {fl(z):6.2f}')
    print(f'soma     | {mean(fa(x) for x in Bt) + sum(sa):6.2f} | {mean(fl(x) for x in Xt) + sum(sl):6.2f}')


def modo_background():
    p, escala, alvo, r = dados()
    _, no, _, Bt = modelos()
    fa = lambda x: arvore.prever(no, x)
    b = bruto(r)
    balcao = [x for x in Bt if x[2] == 0.0]
    print(descrever(r))
    print('jogador  | fundo: todo o treino | fundo: só balcão')
    s1, s2 = shapley(fa, b, Bt), shapley(fa, b, balcao)
    print(f'média    | {mean(fa(x) for x in Bt):20.2f} | {mean(fa(x) for x in balcao):16.2f}')
    for (nome, _), a, c in zip(JOGADORES, s1, s2):
        print(f'{nome:8s} | {a:+20.2f} | {c:+16.2f}')
    print(f'previsão | {fa(b):20.2f} | {fa(b):16.2f}')


def modo_pdp():
    _, no, _, _ = modelos()
    _, (Bv, _), _ = carregar(escalar=False)
    print(f'páginas | previsão média | menor | maior   (árvore, {len(Bv)} encomendas da validação)')
    for pg in range(100, 801, 100):
        prev = [arvore.prever(no, [float(pg)] + x[1:]) for x in Bv]
        print(f'{pg:7d} | {mean(prev):14.2f} | {min(prev):5.2f} | {max(prev):5.2f}')


def modo_flip():
    p, escala, alvo, r = dados()
    (Xt, yt), _, _ = carregar(classe=True)
    w = logistica.ajustar(Xt, yt)
    prob = lambda raw: logistica.probabilidade(w, padronizar(raw, escala))
    b = bruto(r)
    print(descrever(r), f'| retirou em {alvo(r)} dias')
    print(f'probabilidade de atraso | {prob(b):.3f}   (atraso: 7 dias ou mais; corte 0.5)')
    print(f"{'mudança, uma coluna por vez':30s} | probabilidade")
    outro = b[:]; outro[2] = 1.0 - b[2]
    print(f"{'canal: ' + ('site' if outro[2] else 'balcão'):30s} | {prob(outro):.3f}")
    for g, nome in [(None, 'Romance'), (3, 'Infantil'), (4, 'Poesia'), (5, 'Técnico')]:
        x = b[:3] + [0.0, 0.0, 0.0]
        if g is not None: x[g] = 1.0
        if x != b: print(f"{'gênero: ' + nome:30s} | {prob(x):.3f}")
    pg = int(b[0])
    while pg > 0 and prob([float(pg)] + b[1:]) >= 0.5: pg -= 10
    print(f"{f'páginas: de {int(b[0])} para {pg}':30s} | {prob([float(pg)] + b[1:]):.3f}")


def main():
    modos = {'linear': modo_linear, 'shapley': modo_shapley, 'background': modo_background, 'pdp': modo_pdp, 'flip': modo_flip}
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=list(modos))
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
