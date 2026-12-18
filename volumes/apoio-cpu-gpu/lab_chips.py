#!/usr/bin/env python3
"""Laboratório do guia "Como funcionam a CPU e a GPU?" (série Como funciona, volume 8).

Só usa a biblioteca padrão. Os experimentos 1 a 6 são simulações que contam
eventos (instruções, erros de previsão, faltas de cache, passos de faixa).
As contagens são exatas e iguais em qualquer computador.

    python3 lab_chips.py            imprime os sete experimentos e grava lab_chips.json
    python3 lab_chips.py --measure  acrescenta uma medição de tempo no seu computador
"""
import json, random, sys, time

# ------------------------------------------------------------------ experimento 1
# A máquina de bancada: quatro registradores, uma memória e sete instruções.
PESOS = [2, -1, 3, 1]
ENTRADAS = [1, 4, 2, 5]

def programa_produto(n, base_w, base_x):
    return [("PÕE", 0, 0),                    # 0  R0 = 0   (acumulador)
            ("PÕE", 1, 0),                    # 1  R1 = 0   (posição)
            ("LÊ", 2, base_w, 1),             # 2  R2 = memória[base_w + R1]
            ("LÊ", 3, base_x, 1),             # 3  R3 = memória[base_x + R1]
            ("MULT", 2, 3),                   # 4  R2 = R2 × R3
            ("SOMA", 0, 2),                   # 5  R0 = R0 + R2
            ("INC", 1, 1),                    # 6  R1 = R1 + 1
            ("SALTA_SE_MENOR", 1, n, 2),      # 7  se R1 < n, volta para a instrução 2
            ("PARA",)]                        # 8

def executar(programa, memoria, guardar=0):
    reg, pc, passos = [0, 0, 0, 0], 0, []
    cont = {"instruções": 0, "leituras": 0, "saltos_tomados": 0}
    while True:
        ins = programa[pc]; cont["instruções"] += 1; op = ins[0]; prox = pc + 1
        if op == "PÕE": reg[ins[1]] = ins[2]
        elif op == "LÊ": reg[ins[1]] = memoria[ins[2] + reg[ins[3]]]; cont["leituras"] += 1
        elif op == "MULT": reg[ins[1]] *= reg[ins[2]]
        elif op == "SOMA": reg[ins[1]] += reg[ins[2]]
        elif op == "INC": reg[ins[1]] += ins[2]
        elif op == "SALTA_SE_MENOR":
            if reg[ins[1]] < ins[2]: prox = ins[3]; cont["saltos_tomados"] += 1
        if len(passos) < guardar: passos.append({"pc": pc, "op": op, "reg": list(reg)})
        if op == "PARA": break
        pc = prox
    return reg[0], cont, passos

def experimento_1():
    mem = PESOS + ENTRADAS
    r, c, passos = executar(programa_produto(4, 0, 4), mem, guardar=27)
    rnd = random.Random(1); n = 1024
    mem2 = [rnd.randint(-3, 3) for _ in range(2 * n)]
    r2, c2, _ = executar(programa_produto(n, 0, n), mem2)
    assert r2 == sum(a * b for a, b in zip(mem2[:n], mem2[n:]))
    return {"resultado": r, "contagem": c, "passos": passos, "n_grande": n, "contagem_grande": c2}

# ------------------------------------------------------------------ experimento 2
# Previsão de desvio com um contador de dois bits por desvio.
PENA = 15          # ciclos perdidos a cada previsão errada (valor do modelo)
POR_VOLTA = 6      # instruções por volta do laço, um ciclo cada

def erros_de_previsao(resultados):
    estado, erros = 2, 0                      # 0,1 = prevê "não salta"; 2,3 = prevê "salta"
    for tomou in resultados:
        if (estado >= 2) != tomou: erros += 1
        estado = min(3, estado + 1) if tomou else max(0, estado - 1)
    return erros

def experimento_2(n=4096, semente=11):
    rnd = random.Random(semente)
    dados = [rnd.randrange(256) for _ in range(n)]
    saida = {}
    for nome, v in (("embaralhados", dados), ("ordenados", sorted(dados)), ("alternados", [0, 255] * (n // 2))):
        desvio_dado = [x >= 128 for x in v]              # "este valor entra na soma?"
        e_dado = erros_de_previsao(desvio_dado)
        e_laco = erros_de_previsao([True] * (n - 1) + [False])
        ciclos = n * POR_VOLTA + (e_dado + e_laco) * PENA
        saida[nome] = {"erros_dado": e_dado, "erros_laco": e_laco, "ciclos": ciclos,
                       "ciclos_por_valor": round(ciclos / n, 2), "soma": sum(x for x in v if x >= 128)}
    saida["n"] = n; saida["grandes"] = sum(1 for x in dados if x >= 128)
    return saida

# ------------------------------------------------------------------ experimento 3
# Cache: guarda as LINHAS linhas usadas mais recentemente; cada linha tem PALAVRAS números.
LINHAS, PALAVRAS, CUSTO_FALTA = 32, 8, 100

class Cache:
    def __init__(self): self.fila, self.faltas, self.acessos = [], 0, 0
    def ler(self, endereco):
        linha = endereco // PALAVRAS; self.acessos += 1
        if linha in self.fila: self.fila.remove(linha)
        else:
            self.faltas += 1
            if len(self.fila) == LINHAS: self.fila.pop(0)
        self.fila.append(linha)
    def resumo(self):
        return {"acessos": self.acessos, "faltas": self.faltas,
                "ciclos": (self.acessos - self.faltas) + self.faltas * CUSTO_FALTA}

def percorrer(n, por_linhas):
    c = Cache()
    for a in range(n):
        for b in range(n): c.ler(a * n + b if por_linhas else b * n + a)
    return c.resumo()

def multiplicar(n, ordem):
    c = Cache(); A, B, C = 0, n * n, 2 * n * n
    if ordem == "ijk":
        for i in range(n):
            for j in range(n):
                for k in range(n): c.ler(A + i * n + k); c.ler(B + k * n + j); c.ler(C + i * n + j)
    else:                                       # "ikj"
        for i in range(n):
            for k in range(n):
                for j in range(n): c.ler(A + i * n + k); c.ler(B + k * n + j); c.ler(C + i * n + j)
    return c.resumo()

def experimento_3():
    return {"matriz_16": {"linhas": percorrer(16, True), "colunas": percorrer(16, False)},
            "matriz_128": {"linhas": percorrer(128, True), "colunas": percorrer(128, False)},
            "produto_48": {"ijk": multiplicar(48, "ijk"), "ikj": multiplicar(48, "ikj")}}

# ------------------------------------------------------------------ experimento 4
# Faixas paralelas: um grupo de faixas executa a mesma instrução no mesmo passo.
CAMINHO_A, CAMINHO_B = 2, 6        # passos de cada lado de um "se"

def passos_em_faixas(valores, faixas):
    passos = uteis = 0
    for g in range(0, len(valores), faixas):
        grupo = valores[g:g + faixas]
        a = sum(1 for x in grupo if x >= 0); b = len(grupo) - a
        passos += (CAMINHO_A if a else 0) + (CAMINHO_B if b else 0)
        uteis += a * CAMINHO_A + b * CAMINHO_B
    return {"passos": passos, "ocupacao": round(uteis / (passos * faixas), 4)}

def experimento_4(n=4096, semente=21):
    rnd = random.Random(semente)
    v = [rnd.uniform(-1, 1) for _ in range(n)]
    saida = {"n": n, "positivos": sum(1 for x in v if x >= 0), "sem_desvio": {}, "com_desvio": {}}
    for f in (1, 8, 32):
        saida["sem_desvio"][str(f)] = -(-n // f)                    # um passo por grupo
        saida["com_desvio"][str(f)] = {"embaralhados": passos_em_faixas(v, f), "agrupados": passos_em_faixas(sorted(v), f)}
    return saida

# ------------------------------------------------------------------ experimento 5
# Modelo de custo: quando vale mandar o trabalho para a GPU? Unidades arbitrárias de tempo.
# Um trabalho tem d dados e faz r operações com cada dado: n = d × r operações.
# Só os dados atravessam a ponte. As operações acontecem do lado de lá.
CPU_POR_TEMPO = 64        # operações por unidade de tempo: 8 núcleos × 8 faixas
GPU_POR_TEMPO = 4096      # operações por unidade de tempo na GPU
PONTE_POR_TEMPO = 256     # dados transferidos por unidade de tempo entre CPU e GPU
PARTIDA_GPU = 2000        # custo fixo para lançar um trabalho na GPU

def tempos(n, por_dado):
    cpu = n / CPU_POR_TEMPO
    gpu = PARTIDA_GPU + n / GPU_POR_TEMPO + (n / por_dado) / PONTE_POR_TEMPO
    return cpu, gpu

def experimento_5():
    casos = {"1": 1, "1000": 1000}          # operações por dado: somar uma lista; multiplicar matrizes
    linhas = []
    for e in range(10, 31, 4):
        n = 2 ** e; linha = {"n": n, "expoente": e, "cpu": round(n / CPU_POR_TEMPO, 1)}
        for nome, r in casos.items():
            cpu, gpu = tempos(n, r); linha["gpu_" + nome] = round(gpu, 1); linha["ganho_" + nome] = round(cpu / gpu, 2)
        linhas.append(linha)
    resumo = {}
    for nome, r in casos.items():
        por_op = 1 / GPU_POR_TEMPO + 1 / (PONTE_POR_TEMPO * r)
        resumo[nome] = {"empate": round(PARTIDA_GPU / (1 / CPU_POR_TEMPO - por_op)), "teto": round((1 / CPU_POR_TEMPO) / por_op, 2)}
    amdahl = {str(p): {str(s): round(1 / ((1 - p) + p / s), 2) for s in (10, 100, 1000)} for p in (0.5, 0.9, 0.99)}
    return {"linhas": linhas, "resumo": resumo, "razao_de_calculo": GPU_POR_TEMPO / CPU_POR_TEMPO, "amdahl": amdahl}

# ------------------------------------------------------------------ experimento 6
# Quanto de memória um modelo ocupa, e o teto que a memória impõe à geração de texto.
def experimento_6():
    parametros = 8.03e9                                   # Llama 3 8B
    formatos = {"32 bits": 4, "16 bits": 2, "8 bits": 1, "4 bits": 0.5}
    placas = {"24 GB": 24, "32 GB": 32, "80 GB": 80}
    ocupa = {f: round(parametros * b / 1e9, 1) for f, b in formatos.items()}
    cabe = {f: {p: ocupa[f] <= g for p, g in placas.items()} for f in formatos}
    banda = {"1.792 GB/s": 1792, "3.350 GB/s": 3350}
    # passagens completas pelos weights por segundo, com o tamanho exato, antes de arredondar
    teto = {b: round(v / (parametros * 2 / 1e9), 1) for b, v in banda.items()}
    teto8 = {b: round(v / (parametros * 1 / 1e9), 1) for b, v in banda.items()}
    return {"gigabytes": ocupa, "cabe": cabe, "teto_tokens_por_segundo_16_bits": teto, "teto_tokens_por_segundo_8_bits": teto8}

# ------------------------------------------------------------------ experimento 7
# O mesmo cálculo para os Macs de dezembro de 2026: a GPU usa a memória unificada inteira.
MACS = [  # chip, memória em GB, largura de banda em GB/s (fichas da Apple, dezembro de 2026)
    ("M5 Pro", 24, 307), ("M5 Pro", 48, 307), ("M5 Pro", 64, 307),
    ("M5 Max, 32 núcleos de GPU", 36, 460), ("M5 Max, 40 núcleos de GPU", 64, 614),
    ("M5 Max, 40 núcleos de GPU", 128, 614),
    ("M5 Ultra", 96, 1200), ("M5 Ultra", 256, 1200), ("M5 Ultra", 512, 1200)]
FOLGA = 0.75   # hipótese: três quartos da memória para o modelo; o resto, sistema e programas

def experimento_7():
    linhas = []
    for chip, gb, banda in MACS:
        maior = round(FOLGA * gb / 0.5)          # bilhões de parâmetros em 4 bits (0,5 byte cada)
        t8 = round(banda / (8.03e9 * 0.5 / 1e9))
        t70 = round(banda / (70e9 * 0.5 / 1e9)) if 70 * 0.5 <= FOLGA * gb else None
        linhas.append({"chip": chip, "memoria_gb": gb, "banda_gb_s": banda, "maior_em_4_bits_bilhoes": maior,
                       "teto_8b_4_bits": t8, "teto_70b_4_bits": t70})
    return {"folga": FOLGA, "linhas": linhas}

# ------------------------------------------------------------------ medição opcional
def _soma_produtos(args):
    a, b = args; s = 0
    for i in range(a, b): s += (i % 7) * (i % 5)
    return s

def medir(n=4_000_000):
    import multiprocessing as mp
    saida = {"nucleos_visiveis": mp.cpu_count()}
    for p in (1, 2, 4):
        cortes = [(i * n // p, (i + 1) * n // p) for i in range(p)]
        t = time.perf_counter()
        if p == 1: _soma_produtos(cortes[0])
        else:
            with mp.Pool(p) as pool: pool.map(_soma_produtos, cortes)
        saida[str(p)] = round(time.perf_counter() - t, 3)
    return saida

def main():
    r = {"e1": experimento_1(), "e2": experimento_2(), "e3": experimento_3(),
         "e4": experimento_4(), "e5": experimento_5(), "e6": experimento_6(),
         "e7": experimento_7()}
    so = int(sys.argv[sys.argv.index("--so") + 1]) if "--so" in sys.argv else 0
    import builtins
    imprime = builtins.print
    def print(*a, **k):
        if so == 0 or so == atual[0]:
            imprime(*a, **k)
    atual = [1]
    e = r["e1"]
    print("Experimento 1 · máquina de bancada")
    print(f"  produto de {PESOS} por {ENTRADAS} = {e['resultado']}; {e['contagem']['instruções']} instruções, {e['contagem']['leituras']} leituras de memória")
    print(f"  com {e['n_grande']} pares: {e['contagem_grande']['instruções']} instruções, {e['contagem_grande']['leituras']} leituras")
    e = r["e2"]; atual[0] = 2
    print(f"Experimento 2 · previsão de desvio · {e['n']} valores, {e['grandes']} entram na soma")
    for k in ("embaralhados", "ordenados", "alternados"):
        print(f"  {k:13} erros no desvio de dados: {e[k]['erros_dado']:5} | no loop: {e[k]['erros_laco']} | ciclos: {e[k]['ciclos']} ({e[k]['ciclos_por_valor']} por valor)")
    e = r["e3"]; atual[0] = 3
    print(f"Experimento 3 · cache de {LINHAS} linhas de {PALAVRAS} números; falta custa {CUSTO_FALTA} ciclos")
    for nome, chave in (("matriz 16 × 16", "matriz_16"), ("matriz 128 × 128", "matriz_128")):
        for o in ("linhas", "colunas"):
            x = e[chave][o]; print(f"  {nome} por {o:8} acessos {x['acessos']:6} | faltas {x['faltas']:6} | ciclos {x['ciclos']}")
    for o in ("ijk", "ikj"):
        x = e["produto_48"][o]; print(f"  produto 48 × 48, ordem {o}: acessos {x['acessos']} | faltas {x['faltas']} | ciclos {x['ciclos']}")
    e = r["e4"]; atual[0] = 4
    print(f"Experimento 4 · faixas paralelas · {e['n']} valores, {e['positivos']} positivos")
    for f in ("1", "8", "32"):
        d = e["com_desvio"][f]
        print(f"  {f:>2} {'faixa ' if f == '1' else 'faixas'} | sem desvio: {e['sem_desvio'][f]:5} passos | com desvio, embaralhados: {d['embaralhados']['passos']:6} (ocupação {d['embaralhados']['ocupacao']:.0%}) | agrupados: {d['agrupados']['passos']:6} (ocupação {d['agrupados']['ocupacao']:.0%})")
    e = r["e5"]; atual[0] = 5
    print("Experimento 5 · modelo CPU × GPU · ganho da GPU conforme as operações feitas com cada dado")
    for l in e["linhas"]:
        print(f"  n = 2^{l['expoente']:<2} | CPU {l['cpu']:>12} | 1 operação por dado: GPU {l['gpu_1']:>12}, ganho {l['ganho_1']:>5} | 1.000 por dado: GPU {l['gpu_1000']:>10}, ganho {l['ganho_1000']:>5}")
    for nome in ("1", "1000"):
        print(f"  {nome:>4} operação(ões) por dado: empate em n ≈ {e['resumo'][nome]['empate']}; teto do ganho {e['resumo'][nome]['teto']}")
    print(f"  Amdahl: {e['amdahl']}")
    e = r["e6"]; atual[0] = 6
    print("Experimento 6 · memória de um modelo de 8 bilhões de parâmetros")
    print(f"  {e['gigabytes']}"); print(f"  teto de passagens pelos weights por segundo, em 16 bits: {e['teto_tokens_por_segundo_16_bits']}")
    print(f"  em 8 bits: {e['teto_tokens_por_segundo_8_bits']}")
    e = r["e7"]; atual[0] = 7
    print(f"Experimento 7 · o seu Mac · {e['folga']:.0%} da memória para o modelo, weights em 4 bits")
    for l in e["linhas"]:
        t70 = l["teto_70b_4_bits"] if l["teto_70b_4_bits"] is not None else "não cabe"
        print(f"  {l['chip']:26} {l['memoria_gb']:>3} GB {l['banda_gb_s']:>5} GB/s | maior modelo {l['maior_em_4_bits_bilhoes']:>3} bilhões | teto 8B: {l['teto_8b_4_bits']:>3} | 70B: {t70}")
    json.dump(r, open("lab_chips.json", "w"), ensure_ascii=False, indent=1)
    if "--measure" in sys.argv:
        imprime("Medição neste computador (segundos; varia de máquina para máquina):", medir())

if __name__ == "__main__":
    main()
