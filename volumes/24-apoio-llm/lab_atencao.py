"""Laboratório de atenção do guia "Como funciona um LLM?".

Execute com Python 3 (só biblioteca padrão):  python3 lab_atencao.py
Tudo é determinístico. O programa imprime um resumo e grava o histórico
completo em lab_atencao.json, ao lado do script. Leva alguns segundos, porque
repete os treinos com vinte sementes.

A tarefa: duas fichas, cada uma com uma FORMA e uma COR. Um pedido nomeia
uma forma. A resposta certa é a cor da ficha que tem essa forma.

O modelo: cada forma tem um vetor de consulta (usado quando é pedida) e um
vetor de chave (usado quando está em uma ficha). A pontuação de uma ficha é
o produto escalar consulta · chave. Uma softmax transforma as duas
pontuações em pesos de atenção. A saída mistura as cores com esses pesos.
"""
import json
import random
from math import exp, log
from pathlib import Path

FORMAS = ("círculo", "quadrado", "triângulo", "estrela")
CORES = ("azul", "verde", "âmbar", "lilás")
DIM = 2          # coordenadas de cada consulta e de cada chave
TAXA = 2.0       # taxa de aprendizagem
PASSOS = 300
ESCALA = 4.0     # multiplica a mistura de cores antes da softmax de saída
SEMENTE = 7


def softmax(valores):
    maior = max(valores)
    pesos = [exp(v - maior) for v in valores]
    total = sum(pesos)
    return [p / total for p in pesos]


def exemplos(dist_formas, dist_cores=(1, 2, 3), pedidos=(0, 1, 2, 3)):
    """Cada exemplo é (forma1, cor1, forma2, cor2, forma pedida).

    As distâncias são contadas no círculo 0, 1, 2, 3, 0: círculo e quadrado
    são vizinhos (distância 1); círculo e triângulo são opostos (distância 2).
    """
    lista = []
    for f1 in range(4):
        for df in dist_formas:
            f2 = (f1 + df) % 4
            for c1 in range(4):
                for dc in dist_cores:
                    c2 = (c1 + dc) % 4
                    for pedido in (f1, f2):
                        if pedido in pedidos:
                            lista.append((f1, c1, f2, c2, pedido))
    return lista


def exemplos_de_pares(pares):
    """Exemplos para uma lista de pares de formas, com todas as cores."""
    lista = []
    for a, b in pares:
        for f1, f2 in ((a, b), (b, a)):
            for c1 in range(4):
                for dc in (1, 2, 3):
                    for pedido in (f1, f2):
                        lista.append((f1, c1, f2, (c1 + dc) % 4, pedido))
    return lista


VIZINHOS = [(0, 1), (1, 2), (2, 3), (3, 0)]     # pares de formas vizinhas na roda
OPOSTOS = [(0, 2), (1, 3)]                      # círculo–triângulo e quadrado–estrela


def iniciar(semente=None):
    """Valores iniciais pequenos e fixos. Com zeros, o gradiente seria zero."""
    sorteio = random.Random(SEMENTE if semente is None else semente)
    def tabela():
        return [[sorteio.uniform(-0.1, 0.1) for _ in range(DIM)] for _ in range(4)]
    return {"consultas": tabela(), "chaves": tabela()}


def pontuar(modelo, exemplo, modo="normal"):
    f1, _, f2, _, pedido = exemplo
    if modo == "uniforme":
        return [0.0, 0.0]
    consulta = modelo["consultas"][pedido]
    formas = (f2, f1) if modo == "chaves_trocadas" else (f1, f2)
    return [sum(q * k for q, k in zip(consulta, modelo["chaves"][f])) for f in formas]


def prever(modelo, exemplo, modo="normal"):
    _, c1, _, c2, _ = exemplo
    atencao = softmax(pontuar(modelo, exemplo, modo))
    logits = [0.0] * 4
    logits[c1] += ESCALA * atencao[0]
    logits[c2] += ESCALA * atencao[1]
    return atencao, softmax(logits)


def alvo_de(exemplo):
    f1, c1, _, c2, pedido = exemplo
    return c1 if pedido == f1 else c2


def avaliar(modelo, conjunto, modo="normal"):
    acertos, perda, peso_certo = 0, 0.0, 0.0
    for ex in conjunto:
        alvo = alvo_de(ex)
        atencao, prob = prever(modelo, ex, modo)
        escolha = max(range(4), key=prob.__getitem__)
        acertos += int(escolha == alvo)
        perda -= log(prob[alvo])
        peso_certo += atencao[0] if ex[4] == ex[0] else atencao[1]
    n = len(conjunto)
    return {"acertos": acertos, "total": n, "perda": perda / n,
            "atencao_na_ficha_pedida": peso_certo / n}


def atualizar(modelo, treino):
    """Um passo de gradient descent com o batch completo."""
    g_q = [[0.0] * DIM for _ in range(4)]
    g_k = [[0.0] * DIM for _ in range(4)]
    for ex in treino:
        f1, c1, f2, c2, pedido = ex
        alvo = alvo_de(ex)
        atencao, prob = prever(modelo, ex)
        # Derivada da perda em relação a cada peso de atenção.
        d_at = [ESCALA * (prob[c] - int(c == alvo)) for c in (c1, c2)]
        media = sum(a * d for a, d in zip(atencao, d_at))
        # Derivada em relação a cada pontuação (passando pela softmax).
        d_pont = [a * (d - media) for a, d in zip(atencao, d_at)]
        consulta = modelo["consultas"][pedido]
        for forma, d in zip((f1, f2), d_pont):
            chave = modelo["chaves"][forma]
            for j in range(DIM):
                g_q[pedido][j] += d * chave[j] / len(treino)
                g_k[forma][j] += d * consulta[j] / len(treino)
    for f in range(4):
        for j in range(DIM):
            modelo["consultas"][f][j] -= TAXA * g_q[f][j]
            modelo["chaves"][f][j] -= TAXA * g_k[f][j]


def treinar_sem_curva(treino, semente):
    """Só o resultado final, para repetir o treino com muitas sementes."""
    modelo = iniciar(semente)
    for _ in range(PASSOS):
        atualizar(modelo, treino)
    return modelo


def treinar(treino, testes):
    modelo = iniciar()
    curva = []
    for passo in range(PASSOS + 1):
        ponto = {"passo": passo, "treino": avaliar(modelo, treino)}
        for nome, conjunto in testes.items():
            ponto[nome] = avaliar(modelo, conjunto)
        curva.append(ponto)
        if passo < PASSOS:
            atualizar(modelo, treino)
    return modelo, curva


def compatibilidade(modelo):
    """Linha = forma pedida; coluna = forma da ficha; valor = query · key."""
    return [[sum(q * k for q, k in zip(modelo["consultas"][p], modelo["chaves"][f]))
             for f in range(4)] for p in range(4)]


def relatorio(modelo, curva, treino, teste):
    return {"modelo": modelo, "curva": curva,
            "compatibilidade": compatibilidade(modelo),
            "controles": {modo: avaliar(modelo, teste, modo)
                          for modo in ("normal", "uniforme", "chaves_trocadas")},
            "n_treino": len(treino), "n_teste": len(teste)}


def experimento_vizinhos():
    """Treino só com pares de formas vizinhas; teste com os pares opostos."""
    treino, teste = exemplos((1, 3)), exemplos((2,))
    modelo, curva = treinar(treino, {"teste": teste})
    return relatorio(modelo, curva, treino, teste)


def experimento_completo():
    """Todos os pares de formas no treino; o teste traz pares de cores inéditos."""
    treino = exemplos((1, 2, 3), dist_cores=(1, 3))
    teste = exemplos((1, 2, 3), dist_cores=(2,))
    modelo, curva = treinar(treino, {"teste": teste})
    return relatorio(modelo, curva, treino, teste)


def experimento_cinco_pares():
    """Cinco dos seis pares de formas no treino; o teste é o par que faltou."""
    treino = exemplos_de_pares(VIZINHOS + [(1, 3)])
    teste = exemplos_de_pares([(0, 2)])
    modelo, curva = treinar(treino, {"teste": teste})
    return relatorio(modelo, curva, treino, teste)


def experimento_estrela():
    """A estrela aparece nas fichas, mas nunca é pedida durante o treino."""
    treino = exemplos((1, 2, 3), pedidos=(0, 1, 2))
    teste = exemplos((1, 2, 3), pedidos=(3,))
    modelo, curva = treinar(treino, {"teste": teste})
    return relatorio(modelo, curva, treino, teste)


def varrer_sementes(quantas=20):
    """Repete três treinos com sementes de 0 a quantas-1 e guarda o resultado no teste."""
    desenhos = {
        "vizinhos": (exemplos((1, 3)), exemplos((2,))),
        "cinco_pares": (exemplos_de_pares(VIZINHOS + [(1, 3)]), exemplos_de_pares([(0, 2)])),
        "completo": (exemplos((1, 2, 3), dist_cores=(1, 3)), exemplos((1, 2, 3), dist_cores=(2,))),
    }
    saida = {}
    for nome, (treino, teste) in desenhos.items():
        saida[nome] = []
        for semente in range(quantas):
            medidas = avaliar(treinar_sem_curva(treino, semente), teste)
            saida[nome].append({"semente": semente, **medidas})
    return saida


def mediana(valores):
    v = sorted(valores)
    meio = len(v) // 2
    return v[meio] if len(v) % 2 else (v[meio - 1] + v[meio]) / 2


def imprimir(titulo, r):
    print(f"\n{titulo}  ({r['n_treino']} queries de treino, {r['n_teste']} de teste)")
    print("Passo   Loss treino   Loss teste   Acertos teste   Atenção na ficha pedida")
    for passo in (0, 1, 5, 10, 20, 50, 100, PASSOS):
        p = r["curva"][passo]
        print(f"{passo:5d}   {p['treino']['perda']:12.4f}   {p['teste']['perda']:11.4f}"
              f"   {p['teste']['acertos']:6d}/{p['teste']['total']}"
              f"   {p['teste']['atencao_na_ficha_pedida']:14.4f}")
    print("Controles no teste, com o modelo treinado:")
    for modo, m in r["controles"].items():
        print(f"  {modo:16s} {m['acertos']:3d}/{m['total']}   loss {m['perda']:.4f}")
    print("Compatibilidade query · key (linha = forma pedida, coluna = forma da ficha):")
    for nome, linha in zip(FORMAS, r["compatibilidade"]):
        print(f"  {nome:10s}", "  ".join(f"{v:+6.2f}" for v in linha))
    for tabela in ("consultas", "chaves"):
        print(f"  {tabela}:", "  ".join(
            "(" + "; ".join(f"{v:+.2f}" for v in vetor) + ")" for vetor in r["modelo"][tabela]))


if __name__ == "__main__":
    resultados = {"vizinhos": experimento_vizinhos(),
                  "completo": experimento_completo(),
                  "cinco_pares": experimento_cinco_pares(),
                  "estrela": experimento_estrela(),
                  "sementes": varrer_sementes(20)}
    arquivo = Path(__file__).with_name("lab_atencao.json")
    arquivo.write_text(json.dumps(resultados, indent=1), encoding="utf-8")
    imprimir("EXPERIMENTO 1 · só pares vizinhos no treino", resultados["vizinhos"])
    imprimir("EXPERIMENTO 2 · cinco pares no treino, o sexto no teste", resultados["cinco_pares"])
    imprimir("EXPERIMENTO 3 · todos os pares de formas no treino", resultados["completo"])
    imprimir("EXPERIMENTO 4 · a estrela nunca é pedida no treino", resultados["estrela"])
    print("\nVINTE SEMENTES · resultado no teste ao fim do treino")
    print("Desenho        Acertos (mín–mediana–máx)   Atenção na ficha pedida (mín–mediana–máx)   Abaixo de 60%")
    for nome, linhas in resultados["sementes"].items():
        ac = [l["acertos"] for l in linhas]
        at = [l["atencao_na_ficha_pedida"] for l in linhas]
        total = linhas[0]["total"]
        print(f"{nome:12s}   {min(ac):3d}–{mediana(ac):g}–{max(ac)} de {total}"
              f"            {min(at):.3f}–{mediana(at):.3f}–{max(at):.3f}"
              f"                      {sum(a < 0.6 for a in at):2d} de {len(at)}")
    print("\nHistórico completo em", arquivo)
