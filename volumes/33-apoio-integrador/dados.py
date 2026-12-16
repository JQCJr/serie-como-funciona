"""Etapa 1 · Dados: conferir o arquivo bruto, limpar e separar por cliente.

Execute: python3 dados.py check
"""

import argparse
import csv
import hashlib
from collections import Counter

from comum import ATRASO, RAIZ, atrasou, dividir, ler_csv

GENEROS = ('Infantil', 'Poesia', 'Romance', 'Técnico')
CANAIS = ('balcao', 'site')
# resumo SHA-256 do encomendas.csv do volume 18
REFERENCIA = '575dccc8fad1545e'


def problemas(r):
    """A lista de problemas de uma linha. Vazia quando a linha está boa."""
    erros = []
    if r['genero'] not in GENEROS:
        erros.append('gênero fora da lista')
    if r['canal'] not in CANAIS:
        erros.append('canal vazio ou desconhecido')
    if not r['preco_centavos'].isdigit():
        erros.append('preço não é inteiro')
    pag = int(r['paginas'])
    if not 20 <= pag <= 2000:
        erros.append('páginas fora de 20 a 2000')
    return erros


def consertar(r):
    """Conserta o que tem conserto seguro. Devolve a linha nova e o que mudou."""
    r = dict(r)
    feito = []
    if r['genero'].capitalize() in GENEROS and r['genero'] not in GENEROS:
        r['genero'] = r['genero'].capitalize()
        feito.append('gênero')
    if ',' in r['preco_centavos']:
        reais, centavos = r['preco_centavos'].split(',')
        r['preco_centavos'] = str(int(reais) * 100 + int(centavos))
        feito.append('preço')
    return r, feito


def limpar(bruto):
    vistos, limpas = set(), []
    registro = Counter()
    for r in bruto:
        chave = tuple(r.values())
        if chave in vistos:
            registro['repetida, removida'] += 1
            continue
        vistos.add(chave)
        r, feito = consertar(r)
        for f in feito:
            registro[f'{f} consertado'] += 1
        if problemas(r):
            registro['sem conserto, removida'] += 1
            continue
        limpas.append(r)
    return limpas, registro


def check():
    bruto = ler_csv('bruto.csv')
    print('linhas lidas |', len(bruto))
    contagem = Counter(tuple(r.values()) for r in bruto)
    print('linhas repetidas |', sum(n - 1 for n in contagem.values()))
    tipos = Counter(e for r in bruto for e in problemas(r))
    for erro, n in sorted(tipos.items()):
        print(f'{erro} | {n}')
    for r in bruto:
        if problemas(r):
            print(f'  {r["id_pedido"]} | {r["genero"]} | {r["canal"] or "(vazio)"} | '
                  f'{r["paginas"]} | {r["preco_centavos"]}')


def clean():
    limpas, registro = limpar(ler_csv('bruto.csv'))
    for k, n in sorted(registro.items()):
        print(f'{k} | {n}')
    destino = RAIZ / 'dados' / 'encomendas.csv'
    with destino.open('w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=list(limpas[0]), lineterminator='\n')
        escritor.writeheader()
        escritor.writerows(limpas)
    resumo = hashlib.sha256(destino.read_bytes()).hexdigest()[:16]
    print('linhas gravadas |', len(limpas))
    print('resumo SHA-256 |', resumo, '| igual ao do volume 18:', resumo == REFERENCIA)


def split():
    partes = dividir(ler_csv('encomendas.csv'))
    print(f'partição | linhas | clientes | atrasos (≥ {ATRASO} dias)')
    vistos = {}
    for nome, linhas in partes.items():
        clientes = {r['id_cliente'] for r in linhas}
        vistos[nome] = clientes
        print(f'{nome} | {len(linhas)} | {len(clientes)} | {sum(map(atrasou, linhas))}')
    comum = (vistos['treino'] & vistos['teste']) | (vistos['treino'] & vistos['validacao'])
    print('clientes em mais de uma partição |', len(comum))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['check', 'clean', 'split'])
    {'check': check, 'clean': clean, 'split': split}[ap.parse_args().mode]()
