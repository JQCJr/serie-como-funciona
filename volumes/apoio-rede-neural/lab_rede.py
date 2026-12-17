"""Laboratório do guia "Como funciona uma rede neural?".

Execute com Python 3, sem instalar pacotes:   python3 lab_rede.py
Tudo é determinístico. O programa imprime um resumo e grava lab_rede.json ao
lado do script. Leva cerca de um minuto, porque repete os treinos com vinte
pontos de partida.

A tarefa: dois sensores, A e B. O rótulo vale 1 quando as leituras têm sinais
opostos (A × B < 0). A rede tem duas entradas, uma camada oculta de unidades
ReLU e uma saída com sigmoide.

Uma rede é guardada como (unidades, saida, vies):
    unidades = lista de [peso de A, peso de B, viés], uma por unidade oculta
    saida    = lista com um peso por unidade oculta
    vies     = viés da saída
"""
import json
import math
import random
from pathlib import Path

TAXA = 0.2
PASSOS = 200
SEMENTES = 20

# Rede 2–2–1 com os pesos iniciais escolhidos à mão (experimento 1).
PARTIDA_A_MAO = ([[0.6, -0.4, 0.0], [-0.4, 0.6, 0.0]], [0.3, 0.3], 0.0)
# Rede 2–4–1 inteira escolhida à mão: z = 2 × (|A − B| − |A + B|).
QUATRO_A_MAO = ([[1, -1, 0], [-1, 1, 0], [1, 1, 0], [-1, -1, 0]], [2, 2, -2, -2], 0.0)


# ---------- dados ----------
def cantos(por_quadrante, semente, centro=1.0, ruido=0.24):
    """Leituras em torno dos quatro cantos (±centro, ±centro)."""
    rng = random.Random(semente)
    dados = []
    for sinal_a in (-1, 1):
        for sinal_b in (-1, 1):
            for _ in range(por_quadrante):
                a = sinal_a * centro + rng.uniform(-ruido, ruido)
                b = sinal_b * centro + rng.uniform(-ruido, ruido)
                dados.append((a, b, int(a * b < 0)))
    return dados


def perto_dos_eixos(por_quadrante, semente):
    """Um sensor forte (0,8 a 1,0) e o outro fraco (0,02 a 0,2), nos quatro quadrantes."""
    rng = random.Random(semente)
    dados = []
    for sinal_a in (-1, 1):
        for sinal_b in (-1, 1):
            for _ in range(por_quadrante):
                a = sinal_a * rng.uniform(0.8, 1.0)
                b = sinal_b * rng.uniform(0.02, 0.2)
                dados.append((a, b, int(a * b < 0)))
    return dados


def plano(quantos, semente, limite=1.2, margem=0.03):
    """Leituras espalhadas pelo plano inteiro, fora de uma faixa fina em torno dos eixos."""
    rng = random.Random(semente)
    dados = []
    while len(dados) < quantos:
        a, b = rng.uniform(-limite, limite), rng.uniform(-limite, limite)
        if abs(a) > margem and abs(b) > margem:
            dados.append((a, b, int(a * b < 0)))
    return dados


# ---------- rede ----------
def sigmoide(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    t = math.exp(z)
    return t / (1 + t)


def passagem(rede, a, b):
    unidades, saida, vies = rede
    h = [max(0.0, u[0] * a + u[1] * b + u[2]) for u in unidades]
    return h, sum(v * x for v, x in zip(saida, h)) + vies


def logit(rede, a, b):
    return passagem(rede, a, b)[1]


def perda(z, alvo):
    """Entropia cruzada calculada a partir do logit, de forma estável."""
    return max(z, 0) - alvo * z + math.log1p(math.exp(-abs(z)))


def partida_sorteada(largura, semente):
    """Weights uniformes entre −1 e 1. Biases em zero."""
    rng = random.Random(semente)
    unidades = [[rng.uniform(-1, 1), rng.uniform(-1, 1), 0.0] for _ in range(largura)]
    saida = [rng.uniform(-1, 1) for _ in range(largura)]
    return (unidades, saida, 0.0)


def copiar(rede):
    return ([list(u) for u in rede[0]], list(rede[1]), rede[2])


def passo(rede, treino, taxa):
    """Uma atualização com o batch completo. Todas as derivadas usam os weights antigos."""
    unidades, saida, vies = rede
    largura = len(unidades)
    g_u = [[0.0, 0.0, 0.0] for _ in range(largura)]
    g_s = [0.0] * largura
    g_v = 0.0
    for a, b, alvo in treino:
        h, z = passagem(rede, a, b)
        d = sigmoide(z) - alvo
        g_v += d
        for j in range(largura):
            g_s[j] += d * h[j]
            if h[j] > 0:                      # derivada da ReLU: 1 no ramo positivo, 0 no outro
                dj = d * saida[j]
                g_u[j][0] += dj * a
                g_u[j][1] += dj * b
                g_u[j][2] += dj
    n = len(treino)
    novas = [[u[k] - taxa * g_u[j][k] / n for k in range(3)] for j, u in enumerate(unidades)]
    return (novas, [v - taxa * g / n for v, g in zip(saida, g_s)], vies - taxa * g_v / n)


def medir(rede, dados, limiar=0.5):
    soma, acertos, matriz = 0.0, 0, [[0, 0], [0, 0]]
    for a, b, alvo in dados:
        z = logit(rede, a, b)
        previsto = int(z >= 0) if limiar == 0.5 else int(sigmoide(z) >= limiar)
        matriz[alvo][previsto] += 1
        acertos += previsto == alvo
        soma += perda(z, alvo)
    return {"perda": soma / len(dados), "acertos": acertos, "total": len(dados), "matriz": matriz}


def treinar(rede, treino, passos=PASSOS, taxa=TAXA, acompanhar=None):
    """Devolve a rede final e, se pedido, a loss do conjunto 'acompanhar' a cada passo."""
    curva = []
    for _ in range(passos):
        if acompanhar is not None:
            curva.append(medir(rede, acompanhar)["perda"])
        rede = passo(rede, treino, taxa)
    if acompanhar is not None:
        curva.append(medir(rede, acompanhar)["perda"])
    return rede, curva


def faixas(rede, dados):
    """Menor e maior probabilidade atribuída a cada classe real."""
    grupos = [[], []]
    for a, b, alvo in dados:
        grupos[alvo].append(sigmoide(logit(rede, a, b)))
    return [(min(g), max(g)) for g in grupos]


def limiar_entre_classes(rede, dados):
    negativos, positivos = faixas(rede, dados)
    return (negativos[1] + positivos[0]) / 2


def melhor_limiar_unico(rede, dados):
    """Maior número de acertos que um único limiar consegue no conjunto."""
    pontos = [(sigmoide(logit(rede, a, b)), alvo) for a, b, alvo in dados]
    melhor = (0, 0.5)
    for k in range(1, 400):
        t = k / 400
        acertos = sum((p >= t) == bool(alvo) for p, alvo in pontos)
        melhor = max(melhor, (acertos, t))
    return {"acertos": melhor[0], "limiar": melhor[1], "total": len(pontos)}


def mediana(valores):
    v = sorted(valores)
    meio = len(v) // 2
    return v[meio] if len(v) % 2 else (v[meio - 1] + v[meio]) / 2


# ---------- experimentos ----------
def experimento_1():
    """Partida escolhida à mão, treino nos cantos. Guarda o passo de menor loss de validação."""
    treino, validacao = cantos(32, 17), cantos(16, 23)
    rede = copiar(PARTIDA_A_MAO)
    historico, melhor, melhor_perda, escolhido = [], None, math.inf, 0
    for n in range(PASSOS + 1):
        t, v = medir(rede, treino), medir(rede, validacao)
        historico.append({"passo": n, "treino": t["perda"], "validacao": v["perda"],
                          "acertos_treino": t["acertos"], "acertos_validacao": v["acertos"]})
        if v["perda"] < melhor_perda:
            melhor_perda, escolhido, melhor = v["perda"], n, copiar(rede)
        if n < PASSOS:
            rede = passo(rede, treino, TAXA)
    teste = cantos(32, 41)
    sem_h2 = (melhor[0], [melhor[1][0], 0.0], melhor[2])
    limiar_inicial = limiar_entre_classes(PARTIDA_A_MAO, validacao)
    return {"historico": historico, "passo_escolhido": escolhido, "rede": melhor,
            "teste": {"constante": medir(([[0, 0, 0]], [0], 0.0), teste),
                      "inicial": medir(PARTIDA_A_MAO, teste),
                      "inicial_limiar_ajustado": medir(PARTIDA_A_MAO, teste, limiar_inicial),
                      "treinada": medir(melhor, teste),
                      "treinada_sem_h2": medir(sem_h2, teste)},
            "limiar_inicial": limiar_inicial}


def experimento_2():
    """A mesma rede 2–2–1 e os mesmos dados, com vinte partidas sorteadas."""
    treino, validacao, teste = cantos(32, 17), cantos(16, 23), cantos(32, 41)
    linhas = []
    for semente in range(SEMENTES):
        rede, curva = treinar(partida_sorteada(2, semente), treino, acompanhar=validacao)
        longo, _ = treinar(rede, treino, passos=1800)
        linhas.append({"semente": semente, "rede": rede, "curva": curva,
                       **medir(rede, teste), "acertos_com_2000_passos": medir(longo, teste)["acertos"]})
    return linhas


def experimento_3(rede):
    """Onde a regra aprendida no experimento 1 deixa de valer."""
    principal = cantos(32, 41)
    fraco = cantos(32, 53, centro=0.28, ruido=0.06)
    validacao_fraca = cantos(32, 61, centro=0.28, ruido=0.06)
    eixos = perto_dos_eixos(32, 5)
    limiar_fraco = limiar_entre_classes(rede, validacao_fraca)
    varredura = [{"centro": c, **medir(rede, cantos(32, 41, centro=c, ruido=0.05))}
                 for c in (1.0, 0.75, 0.50, 0.28)]
    exemplos = [(a, b, int(a * b < 0), sigmoide(logit(rede, a, b)))
                for a, b in ((1, 0.1), (1, -0.1), (0.3, -0.3), (0.9, 0.2), (0.15, -0.15))]
    return {"fraco": medir(rede, fraco), "faixas_fraco": faixas(rede, fraco),
            "limiar_fraco": limiar_fraco,
            "fraco_limiar_ajustado": medir(rede, fraco, limiar_fraco),
            "principal_limiar_ajustado": medir(rede, principal, limiar_fraco),
            "eixos": medir(rede, eixos), "faixas_eixos": faixas(rede, eixos),
            "melhor_limiar_fraco_mais_eixos": melhor_limiar_unico(rede, fraco + eixos),
            "varredura": varredura, "exemplos": exemplos}


def experimento_4():
    """Dados × capacidade. Cinco desenhos, vinte partidas cada, todos medidos no plano inteiro."""
    treino_cantos, treino_plano = cantos(32, 17), plano(160, 7)
    teste_plano, teste_cantos = plano(512, 8), cantos(32, 41)
    desenhos = [("2–2–1 · cantos", 2, treino_cantos, 200), ("2–4–1 · cantos", 4, treino_cantos, 200),
                ("2–2–1 · plano", 2, treino_plano, 500), ("2–4–1 · plano", 4, treino_plano, 500),
                ("2–8–1 · plano", 8, treino_plano, 500)]
    saida = []
    for nome, largura, treino, passos in desenhos:
        linhas = []
        for semente in range(SEMENTES):
            rede, _ = treinar(partida_sorteada(largura, semente), treino, passos=passos, taxa=0.5)
            linhas.append({"semente": semente, "rede": rede,
                           "plano": medir(rede, teste_plano)["acertos"],
                           "cantos": medir(rede, teste_cantos)["acertos"]})
        saida.append({"nome": nome, "largura": largura, "passos": passos, "linhas": linhas})
    return {"desenhos": saida, "total_plano": len(teste_plano), "total_cantos": len(teste_cantos),
            "quatro_a_mao": medir(QUATRO_A_MAO, teste_plano),
            "treino_plano": treino_plano}


def experimento_5():
    """Batch completo contra batches de um exemplo, com o mesmo número de atualizações e a partida à mão."""
    treino, validacao = cantos(32, 17), cantos(16, 23)
    _, completo = treinar(copiar(PARTIDA_A_MAO), treino, acompanhar=validacao)
    rede, pequeno = copiar(PARTIDA_A_MAO), []
    ordem = random.Random(3)
    fila = []
    for _ in range(PASSOS):
        pequeno.append(medir(rede, validacao)["perda"])
        if not fila:                           # começa uma nova época: embaralha os 128 exemplos
            fila = list(treino)
            ordem.shuffle(fila)
        lote, fila = fila[:1], fila[1:]
        rede = passo(rede, lote, TAXA)
    pequeno.append(medir(rede, validacao)["perda"])
    subidas = sum(1 for i in range(1, len(pequeno)) if pequeno[i] > pequeno[i - 1])
    return {"lote_completo": completo, "lotes_de_1": pequeno, "subidas_lotes_de_1": subidas}


if __name__ == "__main__":
    e1 = experimento_1()
    e2 = experimento_2()
    e3 = experimento_3(e1["rede"])
    e4 = experimento_4()
    e5 = experimento_5()
    arquivo = Path(__file__).with_name("lab_rede.json")
    arquivo.write_text(json.dumps({"e1": e1, "e2": e2, "e3": e3, "e4": e4, "e5": e5}), encoding="utf-8")

    print("EXPERIMENTO 1 · partida escolhida à mão, treino nos cantos")
    print("Passo  Loss-treino  Loss-validação  Acertos-validação")
    primeiro = next(h["passo"] for h in e1["historico"] if h["acertos_validacao"] == 64)
    for h in e1["historico"]:
        if h["passo"] in {0, 10, primeiro, 50, 100, PASSOS}:
            print("%5d  %12.6f  %15.6f  %10d/64" % (h["passo"], h["treino"], h["validacao"], h["acertos_validacao"]))
    for nome, m in e1["teste"].items():
        print("  %-24s loss %.4f | %d/%d" % (nome, m["perda"], m["acertos"], m["total"]))
    print("  limiar ajustado da rede inicial: %.4f" % e1["limiar_inicial"])

    print("\nEXPERIMENTO 2 · rede 2–2–1, vinte partidas sorteadas, teste nos cantos")
    print("  acertos em 128, por semente:", [l["acertos"] for l in e2])
    print("  chegam a 128/128: %d de %d com 200 passos; %d de %d com 2000 passos" % (
        sum(l["acertos"] == 128 for l in e2), SEMENTES,
        sum(l["acertos_com_2000_passos"] == 128 for l in e2), SEMENTES))

    print("\nEXPERIMENTO 3 · a rede do experimento 1 fora dos cantos")
    print("  sinais fracos, limiar 0,5:   %d/128 | faixas por classe %s" % (
        e3["fraco"]["acertos"], [tuple(round(x, 3) for x in f) for f in e3["faixas_fraco"]]))
    print("  sinais fracos, limiar %.4f: %d/128 | teste principal com esse limiar: %d/128" % (
        e3["limiar_fraco"], e3["fraco_limiar_ajustado"]["acertos"], e3["principal_limiar_ajustado"]["acertos"]))
    print("  perto dos eixos, limiar 0,5: %d/128 | faixas por classe %s" % (
        e3["eixos"]["acertos"], [tuple(round(x, 3) for x in f) for f in e3["faixas_eixos"]]))
    m = e3["melhor_limiar_fraco_mais_eixos"]
    print("  melhor limiar único para fracos + eixos: %d/%d (limiar %.4f)" % (m["acertos"], m["total"], m["limiar"]))
    for v in e3["varredura"]:
        print("  centro %.2f | loss %.4f | %d/128" % (v["centro"], v["perda"], v["acertos"]))

    print("\nEXPERIMENTO 4 · dados × capacidade, vinte partidas, teste no plano inteiro (%d pares)" % e4["total_plano"])
    print("  Desenho           Acertos no plano (mín–mediana–máx)   Partidas com 95% ou mais")
    for d in e4["desenhos"]:
        ac = [l["plano"] for l in d["linhas"]]
        print("  %-16s  %d–%g–%d                           %2d de %d" % (
            d["nome"], min(ac), mediana(ac), max(ac),
            sum(a >= 0.95 * e4["total_plano"] for a in ac), SEMENTES))
    print("  rede 2–4–1 escolhida à mão: %d/%d" % (e4["quatro_a_mao"]["acertos"], e4["total_plano"]))
    print("\nEXPERIMENTO 5 · loss de validação depois de 200 atualizações")
    print("  batch completo (128): %.4f | batches de 1: %.4f, com %d passos em que a loss subiu" % (
        e5["lote_completo"][-1], e5["lotes_de_1"][-1], e5["subidas_lotes_de_1"]))
    print("\nResultados completos em", arquivo)
