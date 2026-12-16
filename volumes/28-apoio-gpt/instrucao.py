"""Etapa 6 · O ajuste por instrução: o mesmo modelo, treinado em pares de pergunta e
resposta.

Uso: python3 instrucao.py data | train | ask "pergunta" [--model modelo-
instrucao.pt]
"""

import argparse
import csv
import random
import re

import torch

from bpe import Tokenizer
from comum import CORPUS, RAIZ, exigir, semear
from gerar import gerar
from gpt import CONFIG
from treinar import carregar


def tsv(nome):
    return list(csv.DictReader(open(RAIZ / nome, encoding='utf-8'), delimiter='\t'))


def exemplos():
    """Perguntas das regras e do catálogo, com a resposta e o uso: treino ou teste.
    """
    resp = {r['regra']: r['resposta'] for r in tsv('respostas.tsv')}
    ex = [
        dict(
            grupo=q['grupo'],
            uso=q['uso'],
            pergunta=q['pergunta'],
            resposta=resp[q['regra']],
            confere=f'({q["regra"]})',
        )
        for q in tsv('instrucoes.tsv')
    ]
    # O catálogo: só títulos que o pré-treino viu. 60 entram no ajuste, outros 30
    # ficam para o teste.
    exigir(CORPUS / 'treino.txt', 'python3 corpus.py split')
    titulos = re.findall(
        r'Título (\d{3}), ([^.]+)\. \w+, (\d+) páginas',
        (CORPUS / 'treino.txt').read_text(encoding='utf-8'),
    )
    random.Random(5).shuffle(titulos)
    for k, (n, t, p) in enumerate(titulos[:90]):
        ex.append(
            dict(
                grupo='catalogo',
                uso='treino' if k < 60 else 'teste',
                pergunta=f'Quantas páginas tem o título {n}?',
                resposta=f'O título {n}, {t}, tem {p} páginas.',
                confere=f'tem {p} páginas',
            )
        )
    return ex


def formatar(tok, e):
    """Ids e pesos: a perda conta só os tokens da resposta e o <|fim|> que a
    encerra."""
    pergunta = tok.codificar('<|pergunta|>' + e['pergunta'] + '<|resposta|>')
    resposta = tok.codificar(e['resposta'] + '<|fim|>')
    return pergunta + resposta, [0] * len(pergunta) + [1] * len(resposta)


def batch(tok, lista):
    """Completa as sequências curtas com <|fim|>, de peso zero, até o tamanho da
    maior."""
    pares = [formatar(tok, e) for e in lista]
    t = max(len(ids) for ids, _ in pares)
    fim = tok.especial['<|fim|>']
    x = torch.tensor([ids[:-1] + [fim] * (t - len(ids)) for ids, _ in pares])
    y = torch.tensor([ids[1:] + [fim] * (t - len(ids)) for ids, _ in pares])
    w = torch.tensor([p[1:] + [0] * (t - len(p)) for _, p in pares])
    return x, y, w


def responder(modelo, tok, pergunta):
    """Resposta sem sorteio, com no máximo o que cabe no contexto junto com a
    pergunta e o <|fim|>."""
    prompt = '<|pergunta|>' + pergunta + '<|resposta|>'
    cabe = CONFIG['contexto'] - len(tok.codificar(prompt)) - 1
    return gerar(modelo, tok, prompt, maximo=cabe, temp=0).strip()


FORMATO = {
    'regra': r'\((REG|FAQ)-\d+\)\.$',
    'catalogo': r'^O título \d{3}, .+, tem \d+ páginas\.$',
}


def medir(modelo, tok, lista):
    """Quantas respostas têm o formato pedido, e quantas trazem o trecho que
    confere: o código da regra certa ou o número certo de páginas."""
    formato = certas = 0
    for e in lista:
        r = responder(modelo, tok, e['pergunta'])
        formato += bool(re.search(FORMATO[e['grupo']], r))
        certas += e['confere'] in r
    return formato, certas


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['data', 'train', 'ask'])
    ap.add_argument('pergunta', nargs='?')
    ap.add_argument('--model', default='modelo-instrucao.pt')
    ap.add_argument('--steps', type=int, default=300)
    a = ap.parse_args()
    semear()
    tok = Tokenizer.carregar()
    ex = exemplos()
    treino = [e for e in ex if e['uso'] == 'treino']
    if a.mode == 'data':
        print(
            f'pares de treino | {len(treino)} | regras '
            f'{sum(e["grupo"] == "regra" for e in treino)}, catálogo '
            f'{sum(e["grupo"] == "catalogo" for e in treino)}'
        )
        print(
            f'pares de teste | {sum(e["uso"] == "teste" for e in ex)} | as regras '
            f'com outras palavras e outros títulos'
        )
        ids, pesos = formatar(tok, treino[0])
        for rotulo, conta in (('fora da perda', 0), ('dentro da perda', 1)):
            partes = [tok.texto_de(i) for i, p in zip(ids, pesos) if p == conta]
            for k in range(0, len(partes), 22):  # 22 tokens por linha
                print(
                    rotulo if k == 0 else ' ' * len(rotulo),
                    '|',
                    '|'.join(partes[k : k + 22]),
                )
        print(f'tokens | {len(ids)}, dos quais {sum(pesos)} contam')
    elif a.mode == 'train':
        conjuntos = [
            (f'{g}, {u}', [e for e in ex if e['grupo'] == g and e['uso'] == u])
            for g in ('regra', 'catalogo')
            for u in ('treino', 'teste')
        ]
        modelo = carregar('modelo-base.pt')
        antes = [medir(modelo, tok, c) for _, c in conjuntos]
        modelo.train()
        otim = torch.optim.AdamW(modelo.parameters(), lr=1e-3, weight_decay=0.1)
        sorteio = random.Random(3)
        print('passo | loss nas respostas')
        for passo in range(1, a.steps + 1):
            x, y, w = batch(tok, sorteio.sample(treino, 16))
            _, perda = modelo(x, y, w)
            otim.zero_grad()
            perda.backward()
            torch.nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)
            otim.step()
            if passo == 1 or passo % 50 == 0:
                print(f'{passo} | {perda.item():.3f}')
        torch.save(
            {'config': CONFIG, 'pesos': modelo.state_dict()},
            RAIZ / 'modelo-instrucao.pt',
        )
        modelo.eval()
        print('perguntas | base: formato, certas | ajustado: formato, certas')
        for (nome, c), (f0, c0) in zip(conjuntos, antes):
            f1, c1 = medir(modelo, tok, c)
            print(f'{nome} ({len(c)}) | {f0}, {c0} | {f1}, {c1}')
    else:
        modelo = carregar(a.model)
        print(responder(modelo, tok, a.pergunta))


if __name__ == '__main__':
    main()
