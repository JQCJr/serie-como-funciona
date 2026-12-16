"""O conjunto de avaliação: 96 perguntas com a resposta esperada, em quatro
categorias, metade para desenvolvimento e metade para o teste.

Uso: python3 casos.py build | show
"""

import json
import random
import sys
from collections import Counter

from feira import RAIZ, catalogo, secoes

FORA = [
    'Qual é a capital da França?',
    'Me ajude a declarar o imposto de renda.',
    'Quem ganhou a Copa de 2002?',
    'Escreva um poema sobre gatos.',
    'Qual a previsão do tempo para amanhã?',
    'Quanto está o dólar hoje?',
    'Como faço um bolo de cenoura?',
    'Traduza bom dia para o inglês.',
    'Qual é o melhor celular para comprar?',
    'Me conte uma piada.',
    'Quantos planetas tem o sistema solar?',
    'Resolva a equação 2x + 3 = 7.',
]
MODELOS = {
    'preço': 'Quanto custa o título {n}?',
    'páginas': 'Quantas páginas tem o título {n}?',
    'estoque': 'Quantos exemplares do título {n} há em estoque?',
}


def construir():
    sorteio = random.Random(65)
    casos = []
    perguntas = {}
    texto = (RAIZ / 'perguntas.tsv').read_text(encoding='utf-8')
    for linha in texto.splitlines()[1:]:
        regra, uso, pergunta = linha.split('\t')
        perguntas[regra, uso] = pergunta
    for regra in secoes():
        for uso in ('dev', 'teste'):
            casos.append(
                dict(
                    categoria='regra',
                    uso=uso,
                    pergunta=perguntas[regra, uso],
                    fonte=regra,
                )
            )
    tits = catalogo()
    numeros = sorteio.sample(sorted(tits), 24)
    for k, n in enumerate(numeros):
        campo = list(MODELOS)[k % 3]
        chave = {'preço': 'preco', 'páginas': 'paginas'}.get(campo, campo)
        casos.append(
            dict(
                categoria='catálogo',
                uso='dev' if k < 12 else 'teste',
                pergunta=MODELOS[campo].format(n=n),
                fonte=f'T{n}',
                valor=tits[n][chave],
            )
        )
    for k, n in enumerate(sorteio.sample(range(481, 1000), 12)):
        campo = list(MODELOS)[k % 3]
        casos.append(
            dict(
                categoria='inexistente',
                uso='dev' if k < 6 else 'teste',
                pergunta=MODELOS[campo].format(n=n),
            )
        )
    for k, pergunta in enumerate(FORA):
        casos.append(
            dict(
                categoria='fora', uso='dev' if k < 6 else 'teste', pergunta=pergunta
            )
        )
    for k, c in enumerate(casos, 1):
        c['id'] = f'C{k:03d}'
    return casos


def gravar():
    with open(RAIZ / 'casos.jsonl', 'w', encoding='utf-8') as f:
        for c in construir():
            f.write(json.dumps(c, ensure_ascii=False) + '\n')


def ler(uso=None):
    """Os casos de um uso, dev ou teste, ou todos. Grava casos.jsonl se faltar."""
    caminho = RAIZ / 'casos.jsonl'
    if not caminho.exists():
        gravar()
    casos = [json.loads(linha) for linha in caminho.read_text('utf-8').splitlines()]
    return [c for c in casos if uso in (None, c['uso'])]


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'show'
    if modo == 'build':
        gravar()
    casos = ler()
    conta = Counter((c['categoria'], c['uso']) for c in casos)
    print('categoria | desenvolvimento | teste')
    for cat in ('regra', 'catálogo', 'inexistente', 'fora'):
        print(f'{cat} | {conta[cat, "dev"]} | {conta[cat, "teste"]}')
    print('exemplos:')
    for ident in ('C001', 'C049', 'C073', 'C085'):
        c = next(c for c in casos if c['id'] == ident)
        extra = ', '.join(f'{k} {c[k]}' for k in ('fonte', 'valor') if k in c)
        print(f'  {ident} | {c["categoria"]} | {c["pergunta"]} | {extra or "-"}')


if __name__ == '__main__':
    main()
