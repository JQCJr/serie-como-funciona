"""Peças comuns às cinco etapas: leitura, texto, busca e regressão logística.

Cada peça vem de um volume anterior da série e está aqui reduzida ao que o
projeto usa. O número do volume está no comentário de cada bloco.
"""

import csv
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path
from statistics import mean, pstdev

RAIZ = Path(__file__).resolve().parent
SEMENTE = 2026
ATRASO = 7          # sete dias ou mais até a retirada contam como atraso
GENEROS = ('Infantil', 'Poesia', 'Técnico')   # Romance é a referência
NOMES = ['paginas', 'preco', 'site'] + list(GENEROS)


# ---- dados: leitura e partição por cliente (volumes 18 e 19) ----

def ler_csv(nome):
    with (RAIZ / 'dados' / nome).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def dividir(linhas, semente=SEMENTE):
    """Sorteia os clientes: 60% treino, 20% validação, 20% teste."""
    clientes = sorted({r['id_cliente'] for r in linhas})
    random.Random(semente).shuffle(clientes)
    a, b = len(clientes) * 6 // 10, len(clientes) * 8 // 10
    lado = {c: 'treino' for c in clientes[:a]}
    lado.update({c: 'validacao' for c in clientes[a:b]})
    lado.update({c: 'teste' for c in clientes[b:]})
    partes = {'treino': [], 'validacao': [], 'teste': []}
    for r in linhas:
        partes[lado[r['id_cliente']]].append(r)
    return partes


def atrasou(r):
    return int(int(r['dias_ate_retirada']) >= ATRASO)


# ---- modelo: entradas e regressão logística (volume 19) ----

def bruto(r):
    x = [float(r['paginas']), float(r['preco_centavos']), float(r['canal'] == 'site')]
    return x + [float(r['genero'] == g) for g in GENEROS]


def aprender_escala(treino):
    escala = []
    for j in (0, 1):
        valores = [bruto(r)[j] for r in treino]
        escala.append((mean(valores), pstdev(valores)))
    return escala


def padronizar(x, escala):
    return [(x[j] - m) / d for j, (m, d) in enumerate(escala)] + x[2:]


def sigmoide(z):
    return 1 / (1 + math.exp(-z)) if z >= 0 else math.exp(z) / (1 + math.exp(z))


def probabilidade(w, x):
    return sigmoide(w[0] + sum(p * v for p, v in zip(w[1:], x)))


def perda(w, X, y):
    total = 0.0
    for x, v in zip(X, y):
        p = min(max(probabilidade(w, x), 1e-12), 1 - 1e-12)
        total -= math.log(p) if v == 1 else math.log(1 - p)
    return total / len(y)


def ajustar(X, y, taxa=0.5, passos=1000):
    w = [0.0] * (len(X[0]) + 1)
    for _ in range(passos):
        g = [0.0] * len(w)
        for x, v in zip(X, y):
            erro = probabilidade(w, x) - v
            g[0] += erro
            for j, xj in enumerate(x):
                g[j + 1] += erro * xj
        w = [wj - taxa * gj / len(y) for wj, gj in zip(w, g)]
    return w


def contar(probs, y, limiar):
    """VP, FP, FN e VN para um limiar."""
    vp = sum(p >= limiar and v == 1 for p, v in zip(probs, y))
    fp = sum(p >= limiar and v == 0 for p, v in zip(probs, y))
    fn = sum(p < limiar and v == 1 for p, v in zip(probs, y))
    return vp, fp, fn, len(y) - vp - fp - fn


def ler_modelo():
    caminho = RAIZ / 'modelo.json'
    if not caminho.exists():
        raise SystemExit('Falta o modelo.json. Rode antes: python3 modelo.py fit')
    return json.loads(caminho.read_text(encoding='utf-8'))


# ---- texto e busca BM25 (volume 28) ----

VAZIAS = set("""a o as os um uma uns umas de do da dos das em no na nos nas por pelo
pela pelos pelas para com sem e ou que se ao aos à às é são foi ser está estão tem têm há eu
me meu minha meus minhas você vocês seu sua qual quais quando onde como quanto quantos quantas
até já não sim mais muito este esta isso isto esse essa posso pode podem vou vai ir faço faz
fazer agora dia""".split())
SUFIXOS = ['amentos', 'imentos', 'amento', 'imento', 'mente', 'acoes', 'icoes', 'acao',
           'icao', 'adas', 'ados', 'idas', 'idos', 'ada', 'ado', 'ida', 'ido', 'ando', 'endo',
           'indo', 'aram', 'eram', 'iram', 'avel', 'ivel', 'ar', 'er', 'ir', 'ei', 'ou', 'eu',
           'iu', 'am', 'em', 'as', 'os', 'es', 'a', 'o', 'e', 'i', 's']


def sem_acento(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', texto)
                   if unicodedata.category(c) != 'Mn')


def radical(p):
    if p.isdigit():
        return p
    for s in SUFIXOS:
        if p.endswith(s) and len(p) - len(s) >= 4:
            return p[:-len(s)]
    return p


def termos(texto):
    vazias = {sem_acento(v) for v in VAZIAS}
    palavras = re.findall(r'[a-z0-9]+', sem_acento(texto.lower()))
    return [radical(p) for p in palavras if p not in vazias]


def ler_acervo(pasta='acervo'):
    """Os trechos vigentes: id, documento, título e texto."""
    trechos = []
    for arquivo in sorted((RAIZ / pasta).glob('*.txt')):
        doc = situacao = None
        for linha in arquivo.read_text(encoding='utf-8').splitlines():
            if linha.startswith('# '):
                _sigla, doc, situacao = [p.strip() for p in linha[2:].split('|')]
            elif linha.startswith('## '):
                ident, titulo = [p.strip() for p in linha[3:].split('|')]
                trechos.append({'id': ident, 'documento': doc, 'titulo': titulo,
                                'texto': '', 'situacao': situacao})
            elif linha.strip():
                t = trechos[-1]
                t['texto'] = (t['texto'] + ' ' + linha.strip()).strip()
    return [t for t in trechos if t['situacao'] == 'vigente']


class BM25:
    def __init__(self, trechos, k1=1.5, b=0.75):
        self.trechos, self.k1, self.b = trechos, k1, b
        self.docs = [Counter(termos(t['titulo'] + '. ' + t['texto'])) for t in trechos]
        self.n = len(trechos)
        self.df = Counter(p for d in self.docs for p in d)
        self.medio = sum(sum(d.values()) for d in self.docs) / self.n

    def idf(self, p):
        return math.log(1 + (self.n - self.df[p] + 0.5) / (self.df[p] + 0.5))

    def buscar(self, pergunta, k=3):
        """Os k trechos com mais pontos, com os pontos. Empate: ordem do acervo."""
        q = set(termos(pergunta))
        pontos = []
        for n, d in enumerate(self.docs):
            tam = 1 - self.b + self.b * sum(d.values()) / self.medio
            s = sum(self.idf(p) * d[p] * (self.k1 + 1) / (d[p] + self.k1 * tam)
                    for p in q if p in d)
            if s > 0:
                pontos.append((-s, n))
        return [(self.trechos[n], -s) for s, n in sorted(pontos)[:k]]
