"""Parte IV. Tabelas de dispersão: uma feita à mão, o set do Python e um
filtro de Bloom.

Uso:
  python3 dispersao.py table
  python3 dispersao.py load
  python3 dispersao.py bad
  python3 dispersao.py set
  python3 dispersao.py bloom
"""

import math
import sys

import catalogo


def fnv1a(texto, semente=2166136261):
    """Um número de 32 bits calculado dos bytes do texto. O mesmo texto dá
    sempre o mesmo número, em qualquer máquina e em qualquer execução."""
    h = semente
    for b in texto.encode('utf-8'):
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def soma_letras(texto):
    """Uma função de dispersão ruim: a soma dos códigos das letras."""
    return sum(texto.encode('utf-8'))


class Tabela:
    """Uma lista de baldes; cada balde guarda os pares que caíram nele."""

    def __init__(self, n_baldes, funcao=fnv1a):
        self.baldes = [[] for _ in range(n_baldes)]
        self.funcao = funcao

    def balde(self, chave):
        return self.baldes[self.funcao(chave) % len(self.baldes)]

    def guardar(self, chave, valor):
        b = self.balde(chave)
        for par in b:
            if par[0] == chave:
                par[1] = valor
                return
        b.append([chave, valor])

    def achar(self, chave):
        """Devolve o valor e quantas chaves foram comparadas."""
        comparacoes = 0
        for k, v in self.balde(chave):
            comparacoes += 1
            if k == chave:
                return v, comparacoes
        return None, comparacoes


def medir(tabela, presentes, ausentes):
    tam = [len(b) for b in tabela.baldes]
    vazios = sum(1 for t in tam if t == 0)
    c_pres = sum(tabela.achar(c)[1] for c in presentes) / len(presentes)
    c_aus = sum(tabela.achar(c)[1] for c in ausentes) / len(ausentes)
    return vazios, max(tam), c_pres, c_aus


def chaves():
    livros = catalogo.gerar()
    todos = {t['codigo'] for t in livros}
    ausentes = [f'L{k}' for k in range(10000, 100000) if f'L{k}' not in todos]
    return livros, ausentes[::70]


def table():
    livros, ausentes = chaves()
    tab = Tabela(16384)
    for t in livros:
        tab.guardar(t['codigo'], t)
    t, c = tab.achar('L71630')
    print(catalogo.linha(t))
    print('comparações para achar L71630 |', c)
    print('fnv1a("L71630") |', fnv1a('L71630'), '| balde',
          fnv1a('L71630') % 16384)
    vazios, maior, cp, ca = medir(tab, [t['codigo'] for t in livros], ausentes)
    print(f'baldes | 16384 | vazios {vazios} | maior balde {maior}')
    print(f'comparações em média | presente {cp:.2f} | ausente {ca:.2f}')


def load():
    livros, ausentes = chaves()
    codigos = [t['codigo'] for t in livros]
    print('baldes | carga | vazios | maior balde | comparações, presente | '
          'ausente')
    for n_baldes in (2048, 8192, 16384, 32768, 65536):
        tab = Tabela(n_baldes)
        for c in codigos:
            tab.guardar(c, None)
        vazios, maior, cp, ca = medir(tab, codigos, ausentes)
        print(f'{n_baldes} | {len(codigos) / n_baldes:.2f} | '
              f'{vazios / n_baldes:.1%} | {maior} | {cp:.2f} | {ca:.2f}')


def bad():
    livros, ausentes = chaves()
    titulos = [t['titulo'] for t in livros]
    print('função | baldes usados | maior balde | comparações, presente')
    for nome, f in (('soma das letras', soma_letras), ('fnv1a', fnv1a)):
        tab = Tabela(16384, f)
        for x in titulos:
            tab.guardar(x, None)
        usados = sum(1 for b in tab.baldes if b)
        vazios, maior, cp, _ = medir(tab, titulos, titulos[:1])
        print(f'{nome} | {usados} | {maior} | {cp:.1f}')
    print('maior soma de letras de um título |', max(map(soma_letras, titulos)))


class Chave:
    """Um código que conta quantas vezes é comparado com outro."""
    comparacoes = 0

    def __init__(self, codigo):
        self.codigo = codigo

    def __hash__(self):
        return fnv1a(self.codigo)

    def __eq__(self, outro):
        Chave.comparacoes += 1
        return self.codigo == outro.codigo


def set_():
    livros, ausentes = chaves()
    lista = [Chave(t['codigo']) for t in livros]
    conjunto = set(lista)
    procurar = {'presentes': [Chave(t['codigo']) for t in livros[::100]],
                'ausentes': [Chave(c) for c in ausentes[:200]]}
    print('estrutura | comparações por busca, presente | ausente')
    for nome, onde in (('list', lista), ('set', conjunto)):
        medias = []
        for grupo in procurar.values():
            Chave.comparacoes = 0
            sum(1 for k in grupo if k in onde)
            medias.append(Chave.comparacoes / len(grupo))
        print(f'{nome} | {medias[0]:.1f} | {medias[1]:.2f}')


class Bloom:
    """m bits e k posições por item. Diz 'talvez esteja' ou 'não está'."""

    def __init__(self, m, k):
        self.m, self.k, self.bits = m, k, bytearray((m + 7) // 8)

    def posicoes(self, texto):
        h1, h2 = fnv1a(texto), fnv1a(texto, 16777619) | 1
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def guardar(self, texto):
        for p in self.posicoes(texto):
            self.bits[p // 8] |= 1 << (p % 8)

    def talvez(self, texto):
        return all(self.bits[p // 8] >> (p % 8) & 1
                   for p in self.posicoes(texto))


def bloom():
    livros = catalogo.gerar()
    titulos = [t['titulo'] for t in livros]
    existe = set(titulos)
    p = catalogo.PALAVRAS
    falsos = [f'{a}, {b.lower()} e {c.lower()}' for a in p for b in p
              for c in p if len({a, b, c}) == 3]
    falsos = [x for x in falsos if x not in existe][::2][:20000]
    n = len(titulos)
    print('bits por título | k | bytes | falsos positivos, medidos | '
          'pela fórmula')
    for bpt in (4, 8, 16):
        m = bpt * n
        k = max(1, round(bpt * math.log(2)))
        f = Bloom(m, k)
        for x in titulos:
            f.guardar(x)
        assert all(f.talvez(x) for x in titulos)
        medido = sum(f.talvez(x) for x in falsos) / len(falsos)
        formula = (1 - math.exp(-k * n / m)) ** k
        print(f'{bpt} | {k} | {len(f.bits)} | {medido:.2%} | {formula:.2%}')
    print('títulos testados que não existem |', len(falsos))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    funcs = {'table': table, 'load': load, 'bad': bad, 'set': set_,
             'bloom': bloom}
    if cmd in funcs:
        funcs[cmd]()
    else:
        print(__doc__.strip())


if __name__ == '__main__':
    main()
