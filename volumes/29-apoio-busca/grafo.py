"""Um grafo do acervo: trechos ligados a títulos, gêneros e temas por regras escritas aqui.

Uso: python3 grafo.py show                 (quantos nós e arestas, e os nós mais ligados)
     python3 grafo.py neighbors AV-1       (os vizinhos de um nó)
     python3 grafo.py path AV-6 REG-8      (o caminho mais curto entre dois nós)
     python3 grafo.py ask                  (seis perguntas de duas fontes: BM25 e BM25 com o grafo)
     python3 grafo.py revoked              (o vizinho vigente mais perto de cada trecho revogado)
     python3 grafo.py spread               (a pontuação da busca espalhada pelo grafo)
"""

import re
import sys
from collections import Counter, deque

import busca
import densa
from base import acerto, cosseno, ler_acervo, ler_perguntas, sem_acento

# um tema é ligado a um trecho quando o texto, sem acento e em minúsculas, contém uma destas marcas
TEMAS = {
    "reserva": ["reserv"], "retirada": ["retira"], "esgotado": ["esgot", "lista de espera", "reposicao"],
    "desconto": ["descont", "promoc"], "pagamento": ["pagamento", "pago", "pix", "cartao", "dinheiro"],
    "autógrafos": ["autograf"], "horário": [r"\d+h\b", "abre", "funciona"], "estoque": ["estoque"],
}

PERGUNTAS = [
    ("Os livros de poesia têm desconto para estudantes?", ["AV-6", "REG-8"]),
    ("Quando volta o Cálculo sem pressa e como fico sabendo?", ["AV-1", "REG-14"]),
    ("Posso pagar por Pix a reserva feita no site?", ["REG-5", "AV-5"]),
    ("Se eu não retirar a reserva até sexta, recebo o dinheiro de volta?", ["REG-3", "REG-4"]),
    ("A sessão de autógrafos de 13 de junho é no horário de sempre?", ["REG-9", "AV-2"]),
    ("O espaço infantil abre no feriado de 11 de junho?", ["REG-10", "AV-3"]),
]


def montar(trechos=None):
    """Um dicionário nó -> conjunto de vizinhos. Os nós de entidade começam por gênero:, tema: ou título."""
    trechos = trechos or ler_acervo()
    g = {t["id"]: set() for t in trechos}
    generos = set()

    def ligar(a, b):
        g.setdefault(a, set()).add(b)
        g.setdefault(b, set()).add(a)

    for t in trechos:
        if t["id"].startswith("CAT-"):
            m = re.match(r"Título \d+, [^.]+\. ([^,]+),", t["texto"])
            generos.add(m.group(1))
            ligar(t["id"], "gênero:" + m.group(1))
    for t in trechos:
        texto = sem_acento(t["texto"].lower())
        if not t["id"].startswith("CAT-"):
            for n in re.findall(r"titulo (\d{3})", texto):
                ligar(t["id"], "CAT-" + n)
            for ge in generos:
                if sem_acento(ge.lower()) in texto:
                    ligar(t["id"], "gênero:" + ge)
        for tema, marcas in TEMAS.items():
            if any(re.search(m, texto) for m in marcas):
                ligar(t["id"], "tema:" + tema)
    return g


def eh_trecho(no):
    return ":" not in no


def show():
    g = montar()
    tipos = Counter("trecho" if eh_trecho(n) else n.split(":")[0] for n in g)
    arestas = sum(len(v) for v in g.values()) // 2
    print(f"nós: {len(g)} ({', '.join(f'{k} {v}' for k, v in tipos.most_common())}); arestas: {arestas}")
    print("os nós com mais vizinhos:")
    for n in sorted(g, key=lambda n: (-len(g[n]), n))[:8]:
        print(f"  {n:18s} {len(g[n]):2d} vizinhos")
    sozinhos = sorted(n for n in g if not g[n])
    print(f"trechos sem nenhuma ligação: {len(sozinhos)}" + (f" ({', '.join(sozinhos)})" if sozinhos else ""))


def neighbors(no):
    g = montar()
    if no not in g:
        sys.exit(f"nó desconhecido: {no}")
    print(f"{no}: {len(g[no])} vizinhos")
    for v in sorted(g[no]):
        mais = sorted(x for x in g[v] if x != no and eh_trecho(x))
        print(f"  {v:18s} -> " + (", ".join(mais) if mais else "nenhum outro trecho"))


def caminho(g, a, b):
    """Busca em largura, como no volume de algoritmos: o menor número de arestas de a até b."""
    antes, fila = {a: None}, deque([a])
    while fila:
        x = fila.popleft()
        if x == b:
            break
        for v in sorted(g[x]):
            if v not in antes:
                antes[v] = x
                fila.append(v)
    if b not in antes:
        return None
    p = [b]
    while antes[p[-1]] is not None:
        p.append(antes[p[-1]])
    return p[::-1]


def path(a, b):
    g = montar()
    p = caminho(g, a, b)
    print(" -> ".join(p) if p else f"nenhum caminho de {a} a {b}")
    if p:
        print(f"{len(p) - 1} arestas")


def ligados(g, t):
    """Os trechos ligados a t e a força de cada ligação. Uma citação direta vale 1.
    Uma entidade em comum vale 1 / número de vizinhos dela: quanto mais rara, mais forte."""
    forca = Counter()
    for x in g[t]:
        if eh_trecho(x):
            forca[x] += 1.0
        else:
            for y in g[x]:
                if y != t:
                    forca[y] += 1 / len(g[x])
    return forca


def expandir(g, bm, pergunta, k=3):
    """Os dois primeiros da busca; depois, entre os trechos ligados a eles, o de maior
    pontuação e, no empate, o de ligação mais forte, mesmo com pontuação zero;
    o resto, na ordem da busca."""
    pts = dict(zip(bm.ids, bm.pontos(pergunta)))
    ordem = bm.buscar(pergunta)
    topo = ordem[:2]
    forca = Counter()
    for t in topo:
        forca.update(ligados(g, t))
    candidatos = [v for v in forca if v not in topo]
    extra = sorted(candidatos, key=lambda v: (-pts[v], -forca[v], v))[:1]
    resto = [i for i in ordem if i not in topo and i not in extra]
    return (topo + extra + resto)[:k]


def ask():
    trechos = ler_acervo()
    g = montar(trechos)
    bm = busca.Lexica(trechos, "bm25")
    print("pergunta                                         | fontes      | BM25 | BM25 + grafo")
    s1 = s2 = 0
    for pergunta, fontes in PERGUNTAS:
        a, b = bm.buscar(pergunta)[:3], expandir(g, bm, pergunta)
        n1, n2 = sum(f in a for f in fontes), sum(f in b for f in fontes)
        s1, s2 = s1 + n1, s2 + n2
        print(f"{pergunta[:48]:48s} | {'+'.join(fontes):11s} | {n1} de 2 | {n2} de 2")
    print(f"fontes achadas entre os 3 primeiros: BM25 {s1} de 12; BM25 + grafo {s2} de 12")
    perguntas = ler_perguntas()
    a1 = sum(acerto(bm.buscar(p["texto"]), p["relevantes"], 3) for p in perguntas) / len(perguntas)
    a2 = sum(acerto(expandir(g, bm, p["texto"]), p["relevantes"], 3) for p in perguntas) / len(perguntas)
    print(f"nas {len(perguntas)} perguntas do volume, acerto entre os 3 primeiros: BM25 {a1:.4f}; BM25 + grafo {a2:.4f}")


def revoked():
    trechos = ler_acervo(revogados=True)
    lx, d = busca.Lexica(trechos, "tfidf"), densa.Densa(trechos)
    ids = lx.ids
    vig = [j for j, t in enumerate(trechos) if t["situacao"] == "vigente"]
    print("trecho revogado        | vizinho mais perto, TF-IDF | vizinho mais perto, vetores")
    for i, t in enumerate(trechos):
        if t["situacao"] == "vigente":
            continue
        a = max((sum(x * lx.vetores[j].get(p, 0.0) for p, x in lx.vetores[i].items()), ids[j]) for j in vig)
        b = max((cosseno(d.matriz[i], d.matriz[j]), ids[j]) for j in vig if d.matriz[j])
        print(f"{t['id']:6s} {t['titulo'][:15]:15s} | {a[1]:7s} {a[0]:.3f}{'':12s}| {b[1]:7s} {b[0]:.3f}")


def espalhar(g, bm, pergunta, beta):
    """Cada trecho soma beta vezes a maior pontuação entre os trechos ligados a ele."""
    pts = dict(zip(bm.ids, bm.pontos(pergunta)))
    novo = {}
    for i in bm.ids:
        viz = ligados(g, i)
        novo[i] = pts[i] + beta * max((pts[v] for v in viz), default=0.0)
    return [i for i in sorted(bm.ids, key=lambda i: -novo[i]) if novo[i] > 0]


def spread():
    trechos = ler_acervo()
    g, bm = montar(trechos), busca.Lexica(trechos, "bm25")
    perguntas = [p for p in ler_perguntas() if p["relevantes"]]
    print(f"beta | fontes das 6 perguntas de duas fontes | acerto nas {len(perguntas)} perguntas do volume")
    for beta in (0.0, 0.25, 0.5, 1.0):
        s = sum(sum(f in espalhar(g, bm, q, beta)[:3] for f in fs) for q, fs in PERGUNTAS)
        a = sum(acerto(espalhar(g, bm, p["texto"], beta), p["relevantes"], 3) for p in perguntas) / len(perguntas)
        print(f"{beta:4.2f} | {s:2d} de 12{'':29s}| {a:.4f}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("show", "neighbors", "path", "ask", "revoked", "spread"):
        sys.exit(__doc__)
    op = sys.argv[1]
    if op == "neighbors":
        neighbors(sys.argv[2])
    elif op == "path":
        path(sys.argv[2], sys.argv[3])
    else:
        {"show": show, "ask": ask, "revoked": revoked, "spread": spread}[op]()


if __name__ == "__main__":
    main()
