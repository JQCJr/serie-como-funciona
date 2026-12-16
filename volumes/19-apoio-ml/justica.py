"""O mesmo classificador em dois grupos de clientes: quem pede no balcão e quem pede pelo site.

Execute: python3 justica.py groups     (taxas de acerto e de erro de cada grupo, e a calibração)
         python3 justica.py equalize   (limiares diferentes por grupo para igualar o alarme falso)

As previsões são feitas fora da dobra: cada encomenda de treino e validação é prevista
por uma regressão logística que não a viu, como na cross-validation de avaliar.py.
"""

import argparse
from statistics import mean

import logistica
from base import dividir, dobras, ler, montar

GRUPOS = (('balcão', 'balcao'), ('site', 'site'))
FAIXAS = ((0, 0.2), (0.2, 0.5), (0.5, 0.8), (0.8, 1.01))


def fora_da_dobra():
    """(canal, probabilidade, atrasou) de cada uma das 480 encomendas de treino e validação."""
    p = dividir(ler())
    resultado = []
    for dentro, fora in dobras(p['treino'] + p['validacao']):
        (Xt, yt), (Xo, yo) = montar(dentro, [fora], classe=True)
        w = logistica.ajustar(Xt, yt)
        resultado += [(r['canal'], logistica.probabilidade(w, x), y) for r, x, y in zip(fora, Xo, yo)]
    return resultado


def taxas(grupo, limiar):
    """Avisos, acertos e as três taxas de um grupo, para um limiar."""
    positivos = sum(y for _, _, y in grupo)
    negativos = len(grupo) - positivos
    avisos = [y for _, p, y in grupo if p >= limiar]
    vp = sum(avisos)
    fp = len(avisos) - vp
    return len(avisos), vp, fp, vp / positivos, fp / negativos, vp / len(avisos)


def modo_groups():
    todos = fora_da_dobra()
    print('limiar 0.5 | previsões fora da dobra das 480 encomendas de treino e validação')
    print('grupo | encomendas | atrasos | taxa de atraso | avisos | recall | alarme falso | precisão')
    for nome, canal in GRUPOS:
        g = [o for o in todos if o[0] == canal]
        positivos = sum(y for _, _, y in g)
        n, vp, fp, rec, alarme, prec = taxas(g, 0.5)
        print(f'{nome} | {len(g)} | {positivos} | {positivos / len(g):.3f} | {n} | {rec:.3f} | {alarme:.3f} | {prec:.3f}')
    print('calibração | faixa de probabilidade | encomendas | probabilidade média | proporção que atrasou')
    for nome, canal in GRUPOS:
        g = [o for o in todos if o[0] == canal]
        for a, b in FAIXAS:
            f = [o for o in g if a <= o[1] < b]
            if f:
                print(f'{nome} | {a:.1f} a {min(b, 1):.1f} | {len(f)} | {mean(p for _, p, _ in f):.3f} | {mean(y for _, _, y in f):.3f}')


def modo_equalize():
    todos = fora_da_dobra()
    print('grupo | limiar | avisos | atrasos avisados | alarmes falsos | recall | alarme falso | precisão')
    for nome, canal, limiares in (('balcão', 'balcao', (0.5, 0.6, 0.7)), ('site', 'site', (0.5,))):
        g = [o for o in todos if o[0] == canal]
        for t in limiares:
            n, vp, fp, rec, alarme, prec = taxas(g, t)
            print(f'{nome} | {t:.1f} | {n} | {vp} | {fp} | {rec:.3f} | {alarme:.3f} | {prec:.3f}')


def main():
    modos = {'groups': modo_groups, 'equalize': modo_equalize}
    cli = argparse.ArgumentParser(description='Erros do mesmo classificador em dois grupos.')
    cli.add_argument('modo', choices=list(modos))
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
