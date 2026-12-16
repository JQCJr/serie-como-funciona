"""Três cuidados com números de avaliação que não vêm do seu conjunto: a margem de erro,
a contaminação e o modelo que julga outro modelo.

Uso: python3 externo.py margin          (o intervalo de 95% de uma taxa de acerto, por tamanho do conjunto)
     python3 externo.py contamination   (um modelo que decorou as perguntas, medido nelas e nas reescritas)
     python3 externo.py judge           (um juiz simulado comparando duas respostas, nas duas ordens)
Os "modelos" e o juiz são regras do simulador, como no resto do volume.
"""

import argparse
import math

from app import perguntar
from avaliar import CATEGORIAS, acertou
from casos import ler


def wilson(acertos, n, z=1.96):
    """O intervalo de Wilson para uma proporção: não sai de 0 a 1 nem com poucos casos."""
    p = acertos / n
    meio = (p + z * z / (2 * n)) / (1 + z * z / n)
    raio = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return meio - raio, meio + raio


def margin():
    print('casos | acerto observado | intervalo de 95%')
    for n in (48, 96, 400, 2000):
        a, b = wilson(round(0.875 * n), n)
        print(f'{n:5d} | {round(0.875 * n) / n:16.1%} | de {a:.1%} a {b:.1%}')
    print('87,5% é o acerto do sim-pequeno com o prompt v4: 42 de 48 casos de desenvolvimento')


def respostas(modelo, conjunto):
    out = {}
    for caso in ler(conjunto):
        r = perguntar(caso['pergunta'], 'v4', modelo, False, False)
        out[caso['id']] = (caso, r)
    return out


def contamination():
    """O sim-decorado viu as 48 perguntas de desenvolvimento, com as respostas, no treino.
    Nas que viu, devolve a resposta decorada; nas outras, age como o sim-pequeno."""
    vistos = {c['pergunta'] for c in ler('dev')}
    print('conjunto | modelo       | regra    | catálogo | inexist. | fora   | total')
    for conjunto in ('dev', 'teste'):
        for modelo in ('sim-pequeno', 'sim-decorado'):
            certos = {c: 0 for c in CATEGORIAS}; tot = {c: 0 for c in CATEGORIAS}
            for caso in ler(conjunto):
                tot[caso['categoria']] += 1
                if modelo == 'sim-decorado' and caso['pergunta'] in vistos:
                    certos[caso['categoria']] += 1
                    continue
                r = perguntar(caso['pergunta'], 'v4', 'sim-pequeno', False, False)
                certos[caso['categoria']] += acertou(caso, r['campos'])
            linha = ' | '.join(f'{certos[c]:2d} de {tot[c]:2d}' for c in CATEGORIAS)
            print(f'{conjunto:8s} | {modelo:12s} | {linha} | {sum(certos.values())} de {sum(tot.values())}')


CORTESIA = ' Espero ter ajudado; se precisar de mais alguma coisa, é só perguntar.'


def palavras(t):
    return {w.strip('.,?!:;"()').lower() for w in t.split()} - {''}


def juiz(pergunta, primeira, segunda):
    """Um juiz por regra. Nota: palavras da pergunta que a resposta repete, mais um décimo
    do comprimento. No empate, fica com a que veio primeiro. Dois vícios descritos em
    estudos com juízes de verdade estão aqui de propósito: o gosto por resposta longa e
    a posição."""
    nota = lambda t: len(palavras(pergunta) & palavras(t)) + 0.1 * len(t.split())
    return 1 if nota(primeira) >= nota(segunda) else 2


def texto(r):
    return (r['campos'] or {}).get('resposta') or r['texto']


def judge():
    a, b = respostas('sim-pequeno', 'dev'), respostas('sim-pequeno-2', 'dev')
    um_so, acerta, troca, iguais, invalidos = 0, 0, 0, 0, 0
    for k in a:
        caso, ra = a[k]
        _, rb = b[k]
        oka, okb = acertou(caso, ra['campos']), acertou(caso, rb['campos'])
        v1 = juiz(caso['pergunta'], texto(ra), texto(rb)) == 1     # a primeiro: escolheu a?
        v2 = juiz(caso['pergunta'], texto(rb), texto(ra)) == 2     # b primeiro: escolheu a?
        troca += v1 != v2
        iguais += texto(ra) == texto(rb)
        if oka != okb:
            um_so += 1
            acerta += v1 == oka
            invalidos += rb['problema'] == 'JSON inválido'
    enchida, certas = 0, 0
    for k in a:
        caso, ra = a[k]
        if acertou(caso, ra['campos']):
            certas += 1
            t = texto(ra)
            enchida += juiz(caso['pergunta'], t, t + CORTESIA) == 2
    print('juiz por regra | sim-pequeno contra sim-pequeno-2, prompt v4, 48 casos de desenvolvimento')
    print(f'só um dos dois certo pelo critério | {um_so} casos | o juiz escolhe o certo em {acerta}')
    print(f'  desses, JSON inválido no sim-pequeno-2 | {invalidos}: o juiz lê o texto bruto, mais longo')
    print(f'veredito muda quando a ordem é trocada | {troca} de 48 | respostas idênticas: {iguais}')
    print(f'resposta certa contra a mesma com uma frase de cortesia | o juiz prefere a mais longa em {enchida} de {certas}')


def main():
    ops = {'margin': margin, 'contamination': contamination, 'judge': judge}
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=list(ops))
    ops[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
