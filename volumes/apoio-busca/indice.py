"""Busca em muitos vetores: exata, por hiperplanos (LSH), por células (IVF) e por grafo."""

import random
import sys

import gerar_frases
from base import SEMENTE, media, termos
from densa import Densa

K = 10


def vetores_de_frases():
    """Um vetor por frase distinta do treino. Servem de coleção grande para os índices."""
    modelo = Densa([], pesos="iguais")
    frases = sorted(set(gerar_frases.gerar(20000)))
    base = [(f, modelo.vetor(termos(f))) for f in frases]
    consultas = [modelo.vetor(termos(f)) for f in sorted(set(gerar_frases.gerar(20000, semente=7)) - set(frases))[:100]]
    return [v for _f, v in base if v], [q for q in consultas if q]


def produto(u, v):
    return sum(a * b for a, b in zip(u, v))


def melhores(consulta, vetores, candidatos, k=K):
    return [i for _p, i in sorted(((-produto(consulta, vetores[i]), i) for i in candidatos))[:k]]


class Hiperplanos:
    """LSH: cada tabela corta o espaço com hiperplanos sorteados. A chave é o lado de cada corte."""

    def __init__(self, vetores, bits, tabelas, semente=SEMENTE):
        sorteio = random.Random(semente)
        dim = len(vetores[0])
        plano = lambda: [sorteio.gauss(0, 1) for _ in range(dim)]
        self.planos = [[plano() for _ in range(bits)] for _ in range(tabelas)]
        self.tabelas = [dict() for _ in range(tabelas)]
        for i, v in enumerate(vetores):
            for t, planos in enumerate(self.planos):
                self.tabelas[t].setdefault(self.chave(v, planos), []).append(i)

    @staticmethod
    def chave(v, planos):
        return "".join("1" if produto(v, p) >= 0 else "0" for p in planos)

    def candidatos(self, consulta):
        achados = set()
        for tabela, planos in zip(self.tabelas, self.planos):
            achados.update(tabela.get(self.chave(consulta, planos), []))
        return achados


class Celulas:
    """IVF: o k-médias divide os vetores em células. A busca olha só as de centro mais próximo."""

    def __init__(self, vetores, celulas, voltas=8, semente=SEMENTE):
        sorteio = random.Random(semente)
        self.centros = [list(v) for v in sorteio.sample(vetores, celulas)]
        for _ in range(voltas):
            grupos = [[] for _ in self.centros]
            for i, v in enumerate(vetores):
                grupos[max(range(celulas), key=lambda c: produto(v, self.centros[c]))].append(i)
            for c, membros in enumerate(grupos):
                if membros:
                    dim = len(vetores[0])
                    self.centros[c] = [media(vetores[i][d] for i in membros) for d in range(dim)]
        self.grupos = grupos

    def candidatos(self, consulta, sondas):
        perto = lambda c: -produto(consulta, self.centros[c])
        ordem = sorted(range(len(self.centros)), key=perto)
        return {i for c in ordem[:sondas] for i in self.grupos[c]}


class Grafo:
    """Cada vetor é ligado a alguns vizinhos. A busca anda pelas ligações, para mais perto."""

    def __init__(self, vetores, ligacoes=8, largura=20, podar=False, semente=SEMENTE):
        self.vetores, self.ligacoes = vetores, ligacoes
        self.vizinhos = [[] for _ in vetores]
        ordem = list(range(len(vetores)))
        random.Random(semente).shuffle(ordem)       # a ordem sorteada espalha as ligações
        self.entrada = ordem[0]
        for i in ordem[1:]:
            perto = self.procurar(vetores[i], largura)[0][:ligacoes]
            self.vizinhos[i] = list(perto)
            for j in perto:                              # a ligação vale nos dois sentidos
                self.vizinhos[j].append(i)
                if podar and len(self.vizinhos[j]) > 2 * ligacoes:   # só os mais próximos
                    perto_de_j = lambda k: -produto(vetores[j], vetores[k])
                    self.vizinhos[j] = sorted(self.vizinhos[j], key=perto_de_j)[:2 * ligacoes]

    def procurar(self, consulta, largura):
        """Parte do vetor de entrada e guarda os melhores vistos, até não haver vizinho melhor."""
        visto = {self.entrada}
        fila = [(produto(consulta, self.vetores[self.entrada]), self.entrada)]
        melhores = list(fila)
        while fila:
            fila.sort()
            ponto, no = fila.pop()
            if len(melhores) >= largura and ponto < melhores[0][0]:
                break
            for j in self.vizinhos[no]:
                if j not in visto:
                    visto.add(j)
                    pj = produto(consulta, self.vetores[j])
                    if len(melhores) < largura or pj > melhores[0][0]:
                        fila.append((pj, j)); melhores.append((pj, j))
                        melhores.sort()
                        melhores = melhores[-largura:]
        return [j for _p, j in reversed(melhores)], visto

    def candidatos(self, consulta, largura):
        return self.procurar(consulta, largura)[1]


def medir(vetores, consultas, exatas, candidatos):
    """Recall média contra a busca exata e fração média da coleção que foi comparada."""
    rev, fra = [], []
    for q, certa in zip(consultas, exatas):
        cand = candidatos(q)
        achada = melhores(q, vetores, cand)
        rev.append(len(set(achada) & set(certa)) / K); fra.append(len(cand) / len(vetores))
    return media(rev), media(fra)


def modo_exata():
    vetores, consultas = vetores_de_frases()
    print("vetores |", len(vetores), "| coordenadas |", len(vetores[0]), "| consultas |", len(consultas))
    print("comparações por consulta, busca exata |", len(vetores))
    print("multiplicações por consulta |", len(vetores) * len(vetores[0]))
    for n, nome, mult in ((10**6, "1 milhão", "768 milhões"), (10**8, "100 milhões", "76,8 bilhões")):
        print(f"{nome} de vetores, 768 coordenadas | {mult} de multiplicações | {n * 768 * 4 // 10**9} GB em 32 bits")


def modo_lsh():
    vetores, consultas = vetores_de_frases()
    exatas = [melhores(q, vetores, range(len(vetores))) for q in consultas]
    print("hiperplanos | tabelas | recall dos 10 | fração da coleção comparada")
    for bits in (4, 8, 12):
        for tabelas in (1, 4, 16):
            ind = Hiperplanos(vetores, bits, tabelas)
            r, f = medir(vetores, consultas, exatas, ind.candidatos)
            print(f"{bits} | {tabelas} | {r:.4f} | {f:.4f}")


def modo_ivf():
    vetores, consultas = vetores_de_frases()
    exatas = [melhores(q, vetores, range(len(vetores))) for q in consultas]
    print("células | sondadas | recall dos 10 | fração da coleção comparada")
    for celulas in (16, 64):
        ind = Celulas(vetores, celulas)
        for sondas in (1, 2, 4, 8):
            r, f = medir(vetores, consultas, exatas, lambda q: ind.candidatos(q, sondas))
            print(f"{celulas} | {sondas} | {r:.4f} | {f:.4f}")


def modo_grafo():
    vetores, consultas = vetores_de_frases()
    exatas = [melhores(q, vetores, range(len(vetores))) for q in consultas]
    print("ligações novas por vetor | poda | largura | recall dos 10 | fração comparada")
    for ligacoes, podar in ((4, False), (8, False), (8, True)):
        ind = Grafo(vetores, ligacoes, podar=podar)
        for largura in (10, 40):
            r, f = medir(vetores, consultas, exatas, lambda q: ind.candidatos(q, largura))
            print(f"{ligacoes} | {'sim' if podar else 'não'} | {largura} | {r:.4f} | {f:.4f}")
        total = sum(len(v) for v in ind.vizinhos)
        print(f"  ligações guardadas | {total} | {total / len(vetores):.1f} por vetor | o mais ligado tem {max(len(v) for v in ind.vizinhos)}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "exact"
    {"exact": modo_exata, "lsh": modo_lsh, "ivf": modo_ivf, "graph": modo_grafo}[modo]()
