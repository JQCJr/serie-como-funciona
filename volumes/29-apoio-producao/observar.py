"""Observar o serviço: o que chega mudou? Duas semanas de pedidos e a confiança do modelo.

Uso: python3 observar.py
Na primeira semana chegam as perguntas de que o modelo trata. Na segunda, também chegam
perguntas sobre estacionamento, ônibus e wi-fi, que não são de nenhum dos seis temas.
"""
import argparse
from collections import Counter
from pathlib import Path

from modelo import Modelo, ler_mensagens

AQUI = Path(__file__).resolve().parent
LIMIAR = 0.5           # abaixo disso, a resposta conta como incerta


def fora(conjunto):
    linhas = (AQUI / 'fora.tsv').read_text(encoding='utf-8').splitlines()[1:]
    return [t for c, t in (l.split('\t') for l in linhas) if c == conjunto]


def semanas():
    tema = [t for t, _ in ler_mensagens()[0]['teste']]
    return {'semana 1': tema, 'semana 2': tema + fora('teste') + fora('semana2')}


def main():
    argparse.ArgumentParser(description=__doc__.split('\n')[0]).parse_args()
    modelo = Modelo()
    base = None
    print(f'pedidos | confiança média | incertos (abaixo de {LIMIAR}) | temas mais atribuídos')
    for nome, textos in semanas().items():
        r = modelo.classificar(textos)
        incertos = sum(c < LIMIAR for _, c in r) / len(r)
        temas = Counter(t for t, _ in r).most_common(3)
        media = sum(c for _, c in r) / len(r)
        lista = ', '.join(f'{t} {n}' for t, n in temas)
        print(f'{nome}: {len(r)} | {media:.2f} | {incertos:.1%} | {lista}')
        if base is None:
            base = incertos
        elif incertos > 2 * base + 0.05:
            print(f'   alerta: incertos subiram de {base:.1%} para {incertos:.1%}')
    print('as perguntas novas, e o que o modelo respondeu:')
    for texto, (tema, conf) in zip(fora('semana2'), modelo.classificar(fora('semana2'))):
        print(f'   {texto[:38]:38s} -> {tema} {conf:.2f}')


if __name__ == '__main__':
    main()
