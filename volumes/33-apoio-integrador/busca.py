"""Etapa 3 · Busca: achar o trecho do acervo que responde a uma pergunta.

Execute: python3 busca.py search "Até quando posso retirar?"
"""

import argparse

from comum import BM25, RAIZ, ler_acervo


def ler_perguntas():
    linhas = (RAIZ / 'perguntas.tsv').read_text(encoding='utf-8').splitlines()[1:]
    for linha in linhas:
        ident, tipo, texto, rel = linha.split('\t')
        yield {'id': ident, 'tipo': tipo, 'texto': texto, 'relevantes': set(rel.split(','))}


def buscar(pergunta, k=3, pasta='acervo'):
    """A ferramenta que o agente chama: os k trechos, com id, título e texto."""
    return [dict(t, pontos=round(p, 3)) for t, p in BM25(ler_acervo(pasta)).buscar(pergunta, k)]


def search(pergunta, k=3):
    print('pergunta |', pergunta)
    for pos, t in enumerate(buscar(pergunta, k), 1):
        print(f'  {pos} | {t["id"]} | {t["pontos"]:.3f} | {t["texto"][:64]}')


def measure(k=3):
    indice = BM25(ler_acervo())
    por_tipo = {}
    for q in ler_perguntas():
        achados = {t['id'] for t, _p in indice.buscar(q['texto'], k)}
        por_tipo.setdefault(q['tipo'], []).append(bool(achados & q['relevantes']))
    print(f'tipo de pergunta | perguntas | com um trecho certo entre os {k} primeiros')
    total = []
    for tipo, acertos in por_tipo.items():
        total += acertos
        print(f'{tipo} | {len(acertos)} | {sum(acertos)}')
    print(f'todas | {len(total)} | {sum(total)} | {sum(total) / len(total):.3f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['search', 'measure'])
    ap.add_argument('pergunta', nargs='?', default='Até quando posso retirar o que reservei?')
    ap.add_argument('--k', type=int, default=3, help='quantos trechos mostrar')
    a = ap.parse_args()
    search(a.pergunta, a.k) if a.mode == 'search' else measure()
