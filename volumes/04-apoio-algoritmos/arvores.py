"""Parte VI. Árvores e índices: árvore de busca, trie, índice invertido e
distância de edição.

Uso:
  python3 arvores.py bst
  python3 arvores.py trie "Chuva, v"
  python3 arvores.py index chuva farol
  python3 arvores.py edit "Chuva, vneto e farol"
"""

import re
import sys

import catalogo


class No:
    def __init__(self, chave):
        self.chave, self.esq, self.dir = chave, None, None


def inserir(raiz, chave):
    """Sem recursão: uma árvore torta pode ter milhares de níveis."""
    novo = No(chave)
    if raiz is None:
        return novo
    no = raiz
    while True:
        if chave < no.chave:
            if no.esq is None:
                no.esq = novo
                return raiz
            no = no.esq
        else:
            if no.dir is None:
                no.dir = novo
                return raiz
            no = no.dir


def altura(raiz):
    maior, pilha = 0, [(raiz, 1)]
    while pilha:
        no, nivel = pilha.pop()
        if no:
            maior = max(maior, nivel)
            pilha += [(no.esq, nivel + 1), (no.dir, nivel + 1)]
    return maior


def bst():
    codigos = [t['codigo'] for t in catalogo.gerar()]
    print('títulos | inseridos em | altura | altura mínima')
    casos = [(1000, 'ordem de chegada'), (1000, 'ordem crescente'),
             (4000, 'ordem de chegada'), (4000, 'ordem crescente'),
             (20000, 'ordem de chegada')]
    for n, nome in casos:
        ordem = codigos[:n]
        if nome == 'ordem crescente':
            ordem = sorted(ordem)
        raiz = None
        for c in ordem:
            raiz = inserir(raiz, c)
        print(f'{n} | {nome} | {altura(raiz)} | {n.bit_length()}')


def montar_trie(titulos):
    """Cada nó é um dicionário de letra para nó; '$' marca um título."""
    raiz = {}
    for t in titulos:
        no = raiz
        for letra in t:
            no = no.setdefault(letra, {})
        no['$'] = t
    return raiz


def completar(raiz, prefixo, limite=5):
    no, passos = raiz, 0
    for letra in prefixo:
        passos += 1
        if letra not in no:
            return [], passos
        no = no[letra]
    achados, pilha = [], [no]
    while pilha and len(achados) < limite:
        no = pilha.pop()
        if '$' in no:
            achados.append(no['$'])
        pilha += [no[k] for k in sorted(no, reverse=True) if k != '$']
    return achados, passos


def trie(prefixo):
    titulos = [t['titulo'] for t in catalogo.gerar()]
    raiz = montar_trie(titulos)
    nos, pilha = 0, [raiz]
    while pilha:
        no = pilha.pop()
        nos += 1
        pilha += [v for k, v in no.items() if k != '$']
    achados, passos = completar(raiz, prefixo)
    total = sum(1 for t in titulos if t.startswith(prefixo))
    print(f'nós da trie | {nos} | letras dos 20.000 títulos | '
          f'{sum(map(len, titulos))}')
    print(f'"{prefixo}" | {passos} passos até o prefixo | {total} títulos')
    for a in achados:
        print(' ', a)


def palavras(texto):
    return re.findall(r'\w+', texto.lower())


def index(termos):
    livros = catalogo.gerar()
    indice = {}
    for i, t in enumerate(livros):
        for p in set(palavras(t['titulo'])):
            indice.setdefault(p, []).append(i)
    listas = sorted((indice.get(p, []) for p in termos), key=len)
    resultado = set(listas[0])
    for lst in listas[1:]:
        resultado &= set(lst)
    for p in termos:
        print(f'"{p}" | {len(indice.get(p, []))} títulos')
    print('nos dois |', len(resultado), 'títulos | itens lidos do índice',
          sum(map(len, listas)))
    print('varrendo o catálogo | títulos lidos', len(livros))
    for i in sorted(resultado)[:3]:
        print(' ', catalogo.linha(livros[i]))
    print('palavras no índice |', len(indice))


def distancia(a, b):
    """Menor número de letras trocadas, apagadas ou inseridas para ir de a
    até b. Preenche uma tabela linha a linha; devolve também as células."""
    ant = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        atual = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            troca = ant[j - 1] + (a[i - 1] != b[j - 1])
            atual[j] = min(ant[j] + 1, atual[j - 1] + 1, troca)
        ant = atual
    return ant[-1], len(a) * len(b)


def edit(consulta):
    titulos = [t['titulo'] for t in catalogo.gerar()]
    print('"Porto" e "Ponto" |', distancia('Porto', 'Ponto')[0])
    print('"farol" e "faro" |', distancia('farol', 'faro')[0])
    buscadas = {p for p in palavras(consulta) if len(p) > 2}
    com_palavra = [t for t in titulos if buscadas & set(palavras(t))]
    for nome, cand in (('todos', titulos),
                       ('com uma palavra da consulta', com_palavra)):
        celulas, melhor = 0, []
        for t in cand:
            d, c = distancia(consulta, t)
            celulas += c
            melhor.append((d, t))
        melhor.sort()
        print(f'{nome} | {len(cand)} títulos | {celulas} células')
    for d, t in melhor[:3]:
        print(f'  {d} | {t}')


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'bst':
        bst()
    elif cmd == 'trie':
        trie(sys.argv[2])
    elif cmd == 'index':
        index([p.lower() for p in sys.argv[2:]])
    elif cmd == 'edit':
        edit(sys.argv[2])
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
