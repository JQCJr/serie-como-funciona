"""Regressão logística: a probabilidade de uma retirada atrasar.

Execute: python3 logistica.py fit
"""

import argparse
from math import exp, log
from statistics import mean
from base import NOMES, carregar


def sigmoide(z):
    return 1 / (1 + exp(-z)) if z >= 0 else exp(z) / (1 + exp(z))


def probabilidade(w, x):
    return sigmoide(w[0] + sum(p * v for p, v in zip(w[1:], x)))


def perda_de(probabilidades, y):
    """Loss logarítmica média, também chamada de entropia cruzada."""
    total = 0.0
    for p, v in zip(probabilidades, y):
        p = min(max(p, 1e-12), 1 - 1e-12)
        total -= log(p) if v == 1 else log(1 - p)
    return total / len(y)


def perda(w, X, y):
    return perda_de([probabilidade(w, x) for x in X], y)


def ajustar(X, y, taxa=0.5, passos=1000, anotar=None):
    """Gradient descent. O gradiente tem a forma do da regressão linear."""
    w = [0.0] * (len(X[0]) + 1)
    for passo in range(1, passos + 1):
        g = [0.0] * len(w)
        for x, v in zip(X, y):
            erro = probabilidade(w, x) - v
            g[0] += erro
            for j, xj in enumerate(x):
                g[j + 1] += erro * xj
        w = [wj - taxa * gj / len(y) for wj, gj in zip(w, g)]
        if anotar and passo in anotar:
            anotar[passo] = perda(w, X, y)
    return w


def matriz(probabilidades, y, limiar=0.5):
    """Devolve VP, FP, FN, VN para o limiar dado."""
    vp = fp = fn = vn = 0
    for p, v in zip(probabilidades, y):
        aviso = p >= limiar
        if aviso and v == 1:
            vp += 1
        elif aviso:
            fp += 1
        elif v == 1:
            fn += 1
        else:
            vn += 1
    return vp, fp, fn, vn


def medidas(vp, fp, fn, vn):
    acerto = (vp + vn) / (vp + fp + fn + vn)
    precisao = vp / (vp + fp) if vp + fp else 0.0
    revocacao = vp / (vp + fn) if vp + fn else 0.0
    soma = precisao + revocacao
    f1 = 2 * precisao * revocacao / soma if soma else 0.0
    return acerto, precisao, revocacao, f1


def auc(pontuacoes, y):
    """Chance de um atraso sorteado receber pontuação maior que um não atraso sorteado."""
    positivos = [p for p, v in zip(pontuacoes, y) if v == 1]
    negativos = [p for p, v in zip(pontuacoes, y) if v == 0]
    ganhos = sum((a > b) + 0.5 * (a == b) for a in positivos for b in negativos)
    return ganhos / (len(positivos) * len(negativos))


def modo_ajustar(Xt, yt, Xv, yv):
    marcos = (1, 10, 100, 1000)
    anotar = dict.fromkeys(marcos)
    w = ajustar(Xt, yt, anotar=anotar)
    taxa = mean(yt)
    base = -(taxa * log(taxa) + (1 - taxa) * log(1 - taxa))
    print(f'atrasos no treino | {sum(yt)} de {len(yt)} | proporção {taxa:.4f}')
    print(f'loss de quem responde sempre {taxa:.4f} | {base:.4f}')
    for passo in marcos:
        print(f'loss no passo {passo} | {anotar[passo]:.4f}')
    print('weight | valor')
    for nome, p in zip(['constante'] + NOMES, w):
        print(f'{nome} | {p:.4f}')
    print(f'loss na validação | {perda(w, Xv, yv):.4f}')


def modo_limiar(Xt, yt, Xv, yv):
    w = ajustar(Xt, yt)
    p = [probabilidade(w, x) for x in Xv]
    print(f'atrasos na validação | {sum(yv)} de {len(yv)}')
    print('limiar | VP | FP | FN | VN | acerto | precisão | recall | F1')
    for limiar in (0.9, 0.7, 0.5, 0.3, 0.2, 0.1):
        m = matriz(p, yv, limiar)
        print(
            f'{limiar} | ' + ' | '.join(map(str, m)) + ' | '
            + ' | '.join(f'{v:.4f}' for v in medidas(*m))
        )
    nunca = matriz([0.0] * len(yv), yv)
    print(
        'nunca atrasa | ' + ' | '.join(map(str, nunca)) + ' | '
        + ' | '.join(f'{v:.4f}' for v in medidas(*nunca))
    )


def modo_exemplos(Xt, yt, Xv, yv):
    w = ajustar(Xt, yt)
    print('encomenda | probabilidade de atraso | atrasou?')
    pares = sorted(zip((probabilidade(w, x) for x in Xv), yv), reverse=True)
    for k in (0, 1, 2, len(pares) // 2, len(pares) - 2, len(pares) - 1):
        p, v = pares[k]
        print(f'{k + 1}ª mais provável | {p:.4f} | {"sim" if v else "não"}')


def modo_roc(Xt, yt, Xv, yv):
    w = ajustar(Xt, yt)
    p = [probabilidade(w, x) for x in Xv]
    print('limiar | taxa de verdadeiros positivos | taxa de falsos positivos')
    for limiar in (0.9, 0.7, 0.5, 0.3, 0.2, 0.1, 0.05, 0.01):
        vp, fp, fn, vn = matriz(p, yv, limiar)
        print(f'{limiar} | {vp / (vp + fn):.4f} | {fp / (fp + vn):.4f}')
    print(f'AUC na validação | {auc(p, yv):.4f}')
    print(f'AUC de uma pontuação só com as páginas | {auc([x[0] for x in Xv], yv):.4f}')


def modo_calibracao(Xt, yt, Xv, yv):
    w = ajustar(Xt, yt)
    pares = sorted(zip((probabilidade(w, x) for x in Xv), yv))
    print('grupo | encomendas | probabilidade média | atrasos observados | proporção')
    for g in range(5):
        parte = pares[g * 25:(g + 1) * 25]
        media = mean(p for p, _ in parte)
        atrasos = sum(v for _, v in parte)
        print(f'{g + 1} | {len(parte)} | {media:.4f} | {atrasos} | {atrasos / len(parte):.4f}')


def main():
    modos = {
        'fit': modo_ajustar,
        'threshold': modo_limiar,
        'examples': modo_exemplos,
        'roc': modo_roc,
        'calibration': modo_calibracao,
    }
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('modo', choices=modos)
    (Xt, yt), (Xv, yv), _ = carregar(classe=True)
    modos[cli.parse_args().modo](Xt, yt, Xv, yv)


if __name__ == '__main__':
    main()
