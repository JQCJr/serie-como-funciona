"""Vetores de palavras aprendidos por contagem: coocorrência, PPMI e redução de dimensão."""

import json
import math
import random
import sys
from collections import Counter

from base import RAIZ, SEMENTE, cosseno, ler_acervo, termos

JANELA = 3      # palavras de cada lado que contam como contexto
DIM = 16        # número de coordenadas de cada vetor
MINIMO = 3      # uma palavra precisa aparecer ao menos tantas vezes para ter vetor


def textos_de_treino():
    """As frases geradas por gerar_frases.py e os trechos vigentes do acervo, já em radicais."""
    arquivo = RAIZ / "treino" / "frases.txt"
    if not arquivo.exists():
        import gerar_frases
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text("\n".join(gerar_frases.gerar()) + "\n", encoding="utf-8")
    frases = arquivo.read_text(encoding="utf-8").splitlines()
    return [termos(f) for f in frases] + [termos(t["texto"]) for t in ler_acervo()]


def contar(textos):
    """Quantas vezes cada par de palavras aparece a até JANELA posições de distância."""
    freq = Counter(p for t in textos for p in t)
    vocab = sorted(p for p, n in freq.items() if n >= MINIMO)
    pos = {p: i for i, p in enumerate(vocab)}
    pares = Counter()
    for t in textos:
        ids = [pos[p] for p in t if p in pos]
        for i, a in enumerate(ids):
            for b in ids[i + 1:i + 1 + JANELA]:
                if a != b:
                    pares[(a, b)] += 1; pares[(b, a)] += 1
    return vocab, pares


def ppmi(vocab, pares):
    """PMI positiva: log2 de quanto o par é mais frequente do que o acaso previa."""
    total = sum(pares.values())
    linha = Counter()
    for (a, _b), n in pares.items():
        linha[a] += n
    matriz = [dict() for _ in vocab]
    for (a, b), n in pares.items():
        valor = math.log2(n * total / (linha[a] * linha[b]))
        if valor > 0:
            matriz[a][b] = valor
    return matriz


def vezes(matriz, v):
    return [sum(x * v[j] for j, x in linha.items()) for linha in matriz]


def reduzir(matriz, dim=DIM, voltas=60, semente=SEMENTE):
    """As dim direções principais da matriz simétrica, por iteração com ortogonalização."""
    sorteio = random.Random(semente)
    n = len(matriz)
    base = [[sorteio.gauss(0, 1) for _ in range(n)] for _ in range(dim)]
    for _ in range(voltas):
        base = [vezes(matriz, v) for v in base]
        for i, v in enumerate(base):                       # Gram-Schmidt
            for u in base[:i]:
                p = sum(a * b for a, b in zip(u, v))
                v = [a - p * b for a, b in zip(v, u)]
            norma = math.sqrt(sum(a * a for a in v))
            base[i] = [a / norma for a in v]
    valores = [sum(a * b for a, b in zip(v, vezes(matriz, v))) for v in base]
    ordem = sorted(range(dim), key=lambda i: -abs(valores[i]))
    return [base[i] for i in ordem], [valores[i] for i in ordem]


def treinar(dim=DIM):
    vocab, pares = contar(textos_de_treino())
    direcoes, valores = reduzir(ppmi(vocab, pares), dim)
    vetores = {}
    for i, palavra in enumerate(vocab):
        vetores[palavra] = [round(direcoes[k][i] * math.sqrt(abs(valores[k])), 5) for k in range(dim)]
    return vetores, valores


def carregar():
    """Lê saida/vetores.json. Se o arquivo não existir, treina e grava."""
    arquivo = RAIZ / "saida" / "vetores.json"
    if not arquivo.exists():
        vetores, _ = treinar()
        arquivo.parent.mkdir(exist_ok=True)
        arquivo.write_text(json.dumps(vetores), encoding="utf-8")
    return json.loads(arquivo.read_text(encoding="utf-8"))


def vizinhos(vetores, palavra, n=5):
    r = termos(palavra)[0]
    pares = sorted(((cosseno(vetores[r], v), p) for p, v in vetores.items() if p != r), reverse=True)
    return pares[:n]


def modo_contagens():
    textos = textos_de_treino()
    vocab, pares = contar(textos)
    pos = {p: i for i, p in enumerate(vocab)}
    print("textos |", len(textos), "| palavras |", sum(len(t) for t in textos), "| vocabulário com vetor |", len(vocab))
    print("pares distintos |", len(pares) // 2)
    matriz = ppmi(vocab, pares)
    for palavra in ("retirar", "buscar"):
        r = termos(palavra)[0]
        vistos = sorted(((n, vocab[b]) for (a, b), n in pares.items() if a == pos[r]), reverse=True)[:6]
        print(f"vizinhas de {r}, por contagem | " + " ".join(f"{p}:{n}" for n, p in vistos))
    for palavra in ("retirar", "buscar"):
        r = termos(palavra)[0]
        fortes = sorted(((v, vocab[b]) for b, v in matriz[pos[r]].items()), reverse=True)[:6]
        print(f"vizinhas de {r}, por PPMI | " + " ".join(f"{p}:{v:.2f}" for v, p in fortes))
    a, c = pos[termos("retirar")[0]], pos[termos("banca")[0]]
    total = sum(pares.values()); la = sum(n for (x, _y), n in pares.items() if x == a); lc = sum(n for (x, _y), n in pares.items() if x == c)
    print(f"par retir e banc | juntas {pares[(a, c)]} | retir em {la} pares | banc em {lc} pares | total {total}")
    print(f"PPMI de retir e banc | log2({pares[(a, c)]} x {total} / ({la} x {lc})) = {matriz[a][c]:.4f}")
    a, b = pos[termos("retirar")[0]], pos[termos("buscar")[0]]
    print("retirar e buscar aparecem juntas |", pares.get((a, b), 0), "vezes")
    comuns = len(set(matriz[a]) & set(matriz[b]))
    print("contextos de retirar |", len(matriz[a]), "| de buscar |", len(matriz[b]), "| em comum |", comuns)


def modo_treinar():
    vetores, valores = treinar()
    arquivo = RAIZ / "saida" / "vetores.json"; arquivo.parent.mkdir(exist_ok=True)
    arquivo.write_text(json.dumps(vetores), encoding="utf-8")
    print("palavras com vetor |", len(vetores), "| coordenadas |", DIM, "| números guardados |", len(vetores) * DIM)
    print("maiores valores próprios | " + " ".join(f"{v:.1f}" for v in valores[:6]))
    print("vetor de retir | " + " ".join(f"{x:+.2f}" for x in vetores["retir"][:8]) + " ...")
    print("vetor de busc  | " + " ".join(f"{x:+.2f}" for x in vetores["busc"][:8]) + " ...")
    print("cosseno entre retir e busc |", f"{cosseno(vetores['retir'], vetores['busc']):.4f}")
    print("cosseno entre retir e cachorr |", f"{cosseno(vetores['retir'], vetores['cachorr']):.4f}")
    print("gravado em saida/vetores.json")


def modo_vizinhos():
    vetores = carregar()
    for palavra in ("buscar", "reembolso", "abatimento", "cachorro", "lanche", "carro", "wifi", "filho", "autor", "poesia"):
        print(f"{palavra} | " + " ".join(f"{p}:{c:.2f}" for c, p in vizinhos(vetores, palavra)))


def modo_dimensao():
    import densa, medir
    print("coordenadas | acerto entre os 3, outras palavras | acerto entre os 3, todas | números guardados")
    for dim in (2, 4, 8, 16, 32):
        vetores, _ = treinar(dim)
        busca = densa.Densa(ler_acervo(), vetores)
        r = medir.avaliar(busca.buscar, medir.ler_perguntas())
        print(f"{dim} | {r['outras palavras']:.4f} | {r['todas']:.4f} | {len(vetores) * dim}")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "train"
    {"counts": modo_contagens, "train": modo_treinar, "neighbors": modo_vizinhos, "dimension": modo_dimensao}[modo]()
