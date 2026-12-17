"""Escreve uma sinopse curta para cada título, a partir do gênero, sem as compras.

Uso: python3 sinopses.py
Lê dados/titulos.csv e grava dados/sinopses.csv. A sinopse junta palavras do
gênero, algumas palavras de outros gêneros e os dois nomes do título.
"""

import csv
import random

from comum import DADOS, exigir

SEMENTE = 23
VOCABULARIO = {
    'Poesia': ['versos', 'poemas', 'rima', 'memória', 'silêncio', 'amor',
               'saudade', 'luz', 'sonho', 'corpo', 'tempo', 'voz'],
    'Ficção': ['romance', 'segredo', 'família', 'viagem', 'cidade', 'crime',
               'herança', 'cartas', 'fuga', 'mistério', 'amizade', 'destino'],
    'Infantil': ['menina', 'menino', 'bicho', 'aventura', 'escola', 'brincadeira',
                 'gato', 'dragão', 'amigos', 'medo', 'floresta', 'cores'],
    'Técnico': ['método', 'dados', 'projeto', 'cálculo', 'manual', 'exemplos',
                'ferramentas', 'medida', 'modelo', 'código', 'prática', 'sistema'],
    'História': ['guerra', 'império', 'século', 'revolução', 'documentos', 'cidade',
                 'memória', 'viagem', 'colônia', 'trabalho', 'arquivo', 'família'],
    'Culinária': ['receitas', 'cozinha', 'forno', 'temperos', 'pão', 'doces',
                  'mesa', 'família', 'feira', 'sabor', 'panela', 'quintal'],
}


def main():
    exigir(DADOS / 'titulos.csv', 'python3 gerar.py')
    sorteio = random.Random(SEMENTE)
    with open(DADOS / 'titulos.csv', encoding='utf-8', newline='') as f:
        titulos = list(csv.DictReader(f))
    outros = sorted({p for ps in VOCABULARIO.values() for p in ps})
    linhas = []
    for t in titulos:
        proprias = sorteio.sample(VOCABULARIO[t['genero']], 5)
        alheias = sorteio.sample(outros, 2)
        nomes = t['nome'].split(',')[0].lower().split(' e ')
        palavras = proprias[:3] + nomes + proprias[3:] + alheias
        linhas.append({'titulo': t['titulo'], 'sinopse': ' '.join(palavras)})
    with open(DADOS / 'sinopses.csv', 'w', encoding='utf-8', newline='') as f:
        escrita = csv.DictWriter(f, fieldnames=['titulo', 'sinopse'],
                                 lineterminator='\n')
        escrita.writeheader()
        escrita.writerows(linhas)
    print(f'sinopses | {len(linhas)} | palavras por sinopse | 9')
    for r in linhas[:3]:
        print(f'{r["titulo"]} | {r["sinopse"]}')


if __name__ == '__main__':
    main()
