"""Os mesmos vetores por outro caminho: uma rede treinada por gradiente para reconhecer vizinhos."""

import math
import random
import sys
from collections import Counter

import embeddings
from base import SEMENTE, cosseno, ler_acervo, ler_perguntas, termos

DIM, JANELA, NEGATIVOS, EPOCAS, TAXA = 16, 3, 4, 3, 0.05


def sigmoide(z):
    return 1 / (1 + math.exp(-z)) if z > -30 else 0.0


def pares_de_treino(textos, vocab):
    """Cada palavra com cada vizinha a até JANELA posições: os exemplos positivos."""
    pos = {p: i for i, p in enumerate(vocab)}
    pares = []
    for t in textos:
        ids = [pos[p] for p in t if p in pos]
        for i, a in enumerate(ids):
            for b in ids[max(0, i - JANELA):i] + ids[i + 1:i + 1 + JANELA]:
                if a != b:
                    pares.append((a, b))
    return pares


def treinar(semente=SEMENTE, relato=None):
    """Skip-gram com amostras negativas: uma regressão logística por par de palavras."""
    sorteio = random.Random(semente)
    textos = embeddings.textos_de_treino()
    freq = Counter(p for t in textos for p in t)
    vocab = sorted(p for p, n in freq.items() if n >= embeddings.MINIMO)
    pares = pares_de_treino(textos, vocab)
    n = len(vocab)
    palavra = [[sorteio.uniform(-0.5, 0.5) / DIM for _ in range(DIM)] for _ in range(n)]
    contexto = [[0.0] * DIM for _ in range(n)]
    urna = [i for i, p in enumerate(vocab) for _ in range(int(freq[p] ** 0.75) + 1)]
    for epoca in range(1, EPOCAS + 1):
        sorteio.shuffle(pares)
        perda = 0.0
        for a, b in pares:
            v = palavra[a]
            ajuste = [0.0] * DIM
            falsos = [(sorteio.choice(urna), 0.0) for _ in range(NEGATIVOS)]
            for alvo, rotulo in [(b, 1.0)] + falsos:
                c = contexto[alvo]
                p = sigmoide(sum(x * y for x, y in zip(v, c)))
                perda -= math.log(max(p if rotulo else 1 - p, 1e-12))
                g = TAXA * (rotulo - p)                 # o gradiente da regressão logística
                for k in range(DIM):
                    ajuste[k] += g * c[k]
                    c[k] += g * v[k]
            for k in range(DIM):
                v[k] += ajuste[k]
        if relato:
            relato(epoca, perda / len(pares))
    return {p: palavra[i] for i, p in enumerate(vocab)}, len(pares)


if __name__ == "__main__":
    import densa, medir
    print(f"coordenadas {DIM} | janela {JANELA} | negativos por par {NEGATIVOS} | taxa {TAXA}")
    vetores, pares = treinar(relato=lambda e, p: print(f"epoch {e} | loss média por par {p:.4f}"))
    print("pares de treino |", pares, "| weights ajustados |", 2 * len(vetores) * DIM)
    por_contagem = embeddings.carregar()
    print("palavra | vizinhas pelo skip-gram")
    for palavra in ("buscar", "cachorro", "abatimento"):
        r = termos(palavra)[0]
        viz = sorted(((cosseno(vetores[r], v), p) for p, v in vetores.items() if p != r), reverse=True)[:4]
        print(f"{palavra} | " + " ".join(f"{p}:{c:.2f}" for c, p in viz))
    print(f"retir e busc | skip-gram {cosseno(vetores['retir'], vetores['busc']):.4f} | contagem {cosseno(por_contagem['retir'], por_contagem['busc']):.4f}")
    acervo, perguntas = ler_acervo(), ler_perguntas()
    print("vetores | acerto entre os 3, outras palavras | todas")
    for nome, vs in (("por contagem", por_contagem), ("por skip-gram", vetores)):
        r = medir.avaliar(densa.Densa(acervo, vs).buscar, perguntas)
        print(f"{nome} | {r['outras palavras']:.4f} | {r['todas']:.4f}")
