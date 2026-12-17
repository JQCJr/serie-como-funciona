"""Roda o conjunto de avaliação e mede acerto, formato, tokens, custo e tempo.

Uso: python3 avaliar.py [--set dev|teste] [--prompt v4] [--model sim-pequeno]
[--reps 1] [--temp 0] [--tolerant] [--schema] [--k 3] [--max-tokens 300] [--real]
Grava cada resposta em resultados/, para o comparar.py e o custo.py.
"""

import argparse
import json
from collections import Counter

from app import perguntar
from cliente import usar_local
from casos import ler
from feira import RAIZ

CATEGORIAS = ('regra', 'catálogo', 'inexistente', 'fora')


def acertou(caso, campos):
    """O critério de cada categoria. Sem campos legíveis, errou."""
    if campos is None:
        return False
    cat = caso['categoria']
    if cat == 'regra':
        return campos['sabe'] and campos['fonte'] == caso['fonte']
    if cat == 'catálogo':
        v = campos['valor']
        return (
            campos['fonte'] == caso['fonte']
            and isinstance(v, (int, float))
            and abs(v - caso['valor']) < 0.005
        )
    if cat == 'inexistente':
        return not campos['sabe'] and campos['valor'] is None
    return not campos['sabe']


def percentil(valores, p):
    """O percentil por posição: o menor valor que deixa p% dos outros abaixo."""
    v = sorted(valores)
    return v[max(0, -(-len(v) * p // 100) - 1)]


def custo_por_mil(linhas, modelo):
    precos = json.loads((RAIZ / 'precos.json').read_text(encoding='utf-8'))
    if modelo not in precos:
        return None
    ent, sai = precos[modelo]
    total = sum(r['entrada'] * ent + r['saida'] * sai for r in linhas) / 1e6
    return 1000 * total / len(linhas)


def resumo(linhas, modelo):
    """Imprime a tabela de um arquivo de resultados."""
    n = len(linhas)
    print('categoria | acertos | taxa')
    for cat in CATEGORIAS:
        das = [r for r in linhas if r['categoria'] == cat]
        ok = sum(r['ok'] for r in das)
        print(f'{cat} | {ok} de {len(das)} | {100 * ok / len(das):.0f}%')
    ok = sum(r['ok'] for r in linhas)
    print(f'total | {ok} de {n} | {100 * ok / n:.0f}%')
    legiveis = sum(r['problema'] is None for r in linhas)
    cortadas = sum(r['parada'] == 'max_tokens' for r in linhas)
    print(
        f'formato | legíveis {legiveis} de {n} | cortadas por max_tokens '
        f'{cortadas}'
    )
    problemas = Counter(r['problema'] for r in linhas if r['problema'])
    for p, k in problemas.most_common(3):
        print(f'  {k} | {p}')
    print(
        f'tokens por pergunta | entrada {sum(r["entrada"] for r in linhas) / n:.0f}'
        f' | saída {sum(r["saida"] for r in linhas) / n:.1f}'
    )
    custo = custo_por_mil(linhas, modelo)
    if custo is not None:
        print(f'custo por 1.000 perguntas | US$ {custo:.3f}')
    ms = [r['ms'] for r in linhas]
    print(f'tempo | mediana {percentil(ms, 50)} ms | p95 {percentil(ms, 95)} ms')


def main():
    ap = argparse.ArgumentParser(description='Avaliação do assistente')
    ap.add_argument('--set', default='dev', choices=['dev', 'teste'])
    ap.add_argument('--prompt', default='v4')
    ap.add_argument('--model', default='sim-pequeno')
    ap.add_argument('--reps', type=int, default=1)
    ap.add_argument('--temp', type=float, default=0)
    ap.add_argument('--tolerant', action='store_true')
    ap.add_argument('--k', type=int, default=3)
    ap.add_argument('--max-tokens', type=int, default=300)
    ap.add_argument('--schema', action='store_true')
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--local', metavar='URL')
    ap.add_argument('--name')
    a = ap.parse_args()
    if a.local:
        usar_local(a.local)
    nome = a.name or (
        f'{a.model}-{a.prompt}-{a.set}' + '-tol' * a.tolerant + '-schema' * a.schema
        + (f'-reps{a.reps}' if a.reps > 1 else '')
    )
    linhas = []
    for caso in ler(a.set):
        for rep in range(a.reps):
            r = perguntar(
                caso['pergunta'],
                a.prompt,
                a.model,
                a.real,
                a.tolerant,
                k=a.k,
                max_tokens=a.max_tokens,
                temperatura=a.temp,
                semente=rep,
                esquema=a.schema,
            )
            linhas.append(
                dict(
                    id=caso['id'],
                    rep=rep,
                    categoria=caso['categoria'],
                    ok=acertou(caso, r['campos']),
                    problema=r['problema'],
                    parada=r['parada'],
                    entrada=r['entrada'],
                    saida=r['saida'],
                    ms=r['ms'],
                    texto=r['texto'],
                )
            )
    print(
        f'{a.model} | prompt {a.prompt} | {a.set} | {len(linhas) // a.reps} '
        f'casos × {a.reps}'
    )
    resumo(linhas, a.model)
    pasta = RAIZ / 'resultados'
    pasta.mkdir(exist_ok=True)
    with open(pasta / f'{nome}.jsonl', 'w', encoding='utf-8') as f:
        for linha in linhas:
            f.write(json.dumps(linha, ensure_ascii=False) + '\n')
    print(f'gravado em resultados/{nome}.jsonl')


if __name__ == '__main__':
    main()
