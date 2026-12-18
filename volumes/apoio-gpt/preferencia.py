"""Etapa 7 · O ajuste por preferência: DPO, com pares de resposta preferida e
rejeitada.

Uso: python3 preferencia.py pairs | train [--pure] | ask "pergunta"
     python3 preferencia.py check NÚMERO "resposta"   (as duas medidas, sem modelo)
"""

import argparse
import random

import torch
from torch.nn import functional as F

from bpe import Tokenizer
from comum import RAIZ, semear
from gpt import CONFIG
from instrucao import batch, exemplos, responder
from treinar import carregar

BETA = 0.1


def perguntas():
    """As perguntas do volume e 60 títulos que o catálogo não tem (ele vai de 001 a
    400)."""
    ex = exemplos()
    catalogo = [e for e in ex if e['grupo'] == 'catalogo' and e['uso'] == 'treino'][
        :30
    ]
    for k, n in enumerate(random.Random(11).sample(range(500, 1000), 60)):
        ex.append(
            dict(
                grupo='inexistente',
                uso='treino' if k < 30 else 'teste',
                pergunta=f'Quantas páginas tem o título {n}?',
                resposta=f'O catálogo da feira não tem o título {n}.',
                confere='não tem o título',
            )
        )
    return ex, catalogo


def pares(modelo, tok, ex, catalogo):
    """Para um título que existe, a resposta certa ganha da recusa. Para um que não
    existe, a recusa ganha da resposta que o próprio modelo ajustado inventa."""
    lista = []
    for e in catalogo + [
        e for e in ex if e['grupo'] == 'inexistente' and e['uso'] == 'treino'
    ]:
        n = e['pergunta'].split()[-1].rstrip('?')
        recusa = f'O catálogo da feira não tem o título {n}.'
        if e['grupo'] == 'catalogo':
            lista.append(
                dict(pergunta=e['pergunta'], melhor=e['resposta'], pior=recusa)
            )
        else:
            lista.append(
                dict(
                    pergunta=e['pergunta'],
                    melhor=recusa,
                    pior=responder(modelo, tok, e['pergunta']),
                )
            )
    return lista


def logp(modelo, tok, lista, campo):
    """Soma do log da probabilidade de cada token da resposta, e quantos tokens ela
    tem."""
    x, y, w = batch(
        tok, [dict(pergunta=p['pergunta'], resposta=p[campo]) for p in lista]
    )
    logits, _ = modelo(x)
    lp = F.log_softmax(logits, dim=-1).gather(-1, y.unsqueeze(-1)).squeeze(-1)
    return (lp * w).sum(dim=1), w.sum(dim=1)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['pairs', 'train', 'ask', 'check'])
    ap.add_argument('pergunta', nargs='?')
    ap.add_argument('resposta', nargs='?', help='só no check')
    ap.add_argument(
        '--pure',
        action='store_true',
        help='só a loss do DPO, sem o termo da resposta preferida',
    )
    ap.add_argument('--steps', type=int, default=120)
    a = ap.parse_args()
    if a.mode == 'check':  # um título fora do catálogo e uma resposta
        e = dict(grupo='inexistente',
                 resposta=f'O catálogo da feira não tem o título {a.pergunta}.')
        print(f'recusa, pela frase | {"sim" if "não tem o título" in a.resposta else "não"}')
        print(f'certa, recusa exata | {"sim" if acerta(e, a.resposta) else "não"}')
        return
    semear()
    tok = Tokenizer.carregar()
    saida = 'modelo-dpo-puro.pt' if a.pure else 'modelo-preferencia.pt'
    if a.mode == 'ask':
        print(responder(carregar('modelo-preferencia.pt'), tok, a.pergunta))
        return
    ex, catalogo = perguntas()
    referencia = carregar('modelo-instrucao.pt')
    lista = pares(referencia, tok, ex, catalogo)
    if a.mode == 'pairs':
        print(f'pares | {len(lista)} | 30 títulos que existem, 30 que não existem')
        for p in (lista[0], lista[-2], lista[-1]):
            print(f'pergunta | {p["pergunta"]}')
            print(f'  preferida | {p["melhor"]}')
            print(f'  rejeitada | {p["pior"]}')
        return
    # a referência fica congelada: o DPO mede o quanto a política se afastou dela
    with torch.no_grad():
        ref_m, _ = logp(referencia, tok, lista, 'melhor')
        ref_p, _ = logp(referencia, tok, lista, 'pior')
    politica = carregar('modelo-instrucao.pt')
    politica.train()
    otim = torch.optim.AdamW(politica.parameters(), lr=5e-5)
    print('passo | loss | pares em que a preferida subiu mais que a rejeitada')
    for passo in range(1, a.steps + 1):
        m, n_m = logp(politica, tok, lista, 'melhor')
        p, _ = logp(politica, tok, lista, 'pior')
        margem = BETA * ((m - ref_m) - (p - ref_p))
        perda = -F.logsigmoid(margem).mean()
        if not a.pure:  # também mantém alta a probabilidade da preferida, por token
            perda = perda - (m / n_m).mean()
        otim.zero_grad()
        perda.backward()
        torch.nn.utils.clip_grad_norm_(politica.parameters(), 1.0)
        otim.step()
        if passo == 1 or passo % 20 == 0:
            print(
                f'{passo} | {perda.item():.3f} | {int((margem > 0).sum())} de '
                f'{len(lista)}'
            )
    torch.save({'config': CONFIG, 'pesos': politica.state_dict()}, RAIZ / saida)
    politica.eval()
    print(f'gravado | {saida}')
    print('perguntas | instrução: certas, recusas | preferência: certas, recusas')
    for g, u in (
        ('catalogo', 'treino'),
        ('catalogo', 'teste'),
        ('inexistente', 'treino'),
        ('inexistente', 'teste'),
        ('regra', 'teste'),
    ):
        c = (
            catalogo
            if (g, u) == ('catalogo', 'treino')
            else [e for e in ex if e['grupo'] == g and e['uso'] == u]
        )
        linha = []
        for mod in (referencia, politica):
            respostas = [responder(mod, tok, e['pergunta']) for e in c]
            certas = sum(acerta(e, r) for e, r in zip(c, respostas))
            linha.append(
                f'{certas}, {sum("não tem o título" in r for r in respostas)}'
            )
        print(f'{g}, {u} ({len(c)}) | {linha[0]} | {linha[1]}')


def acerta(e, r):
    """Certa: num título do catálogo, o dado esperado aparece; num inexistente, a resposta é a
    recusa com o mesmo número e nada mais. A coluna recusas só procura a frase."""
    if e['grupo'] == 'inexistente':
        return r.strip() == e['resposta']
    return e['confere'] in r


if __name__ == '__main__':
    main()
