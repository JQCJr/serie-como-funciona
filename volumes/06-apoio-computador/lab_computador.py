#!/usr/bin/env python3
"""Laboratório do guia "Como funciona um computador?" (série Como funciona, volume 6).

Só usa a biblioteca padrão. Os seis experimentos são simulações e contas exatas:
os resultados são iguais em qualquer computador.

    python3 lab_computador.py           imprime os experimentos e grava lab_computador.json
    python3 lab_computador.py --meu     acrescenta dados do computador em que o programa roda
    python3 lab_computador.py --medir   acrescenta três medições de tempo neste computador
    python3 lab_computador.py --so 5    imprime só o experimento 5 (1 a 6)
Opções que mudam um valor, para as caixas "O que mudar" do volume:
    --frase TEXTO       a frase do experimento 1
    --fatia MS          a fatia de tempo do experimento 5, em milissegundos
    --bloco BYTES --blocos N   o tamanho e o número de blocos do experimento 6
Com uma opção dessas, o programa não grava lab_computador.json: a referência é a do padrão.
"""
import json, sys

def opcao(nome, padrao, tipo=str):
    """O valor depois de --nome na linha de comando, ou o padrão."""
    if nome in sys.argv:
        return tipo(sys.argv[sys.argv.index(nome) + 1])
    return padrao

FRASE = opcao("--frase", "Olá, mundo")
FATIA = opcao("--fatia", 10, int)
MUDOU = any(o in sys.argv for o in ("--frase", "--fatia", "--bloco", "--blocos"))

# ------------------------------------------------------------------ experimento 1
# Texto vira números, números viram bits.
def experimento_1():
    def bits(b): return " ".join(f"{x:08b}" for x in b)
    letras = {c: {"codigo": ord(c), "bytes": len(c.encode("utf-8")), "bits": bits(c.encode("utf-8"))} for c in ("A", "a", "é", "ç", "€", "😀")}
    frase = FRASE
    return {"letras": letras, "frase": frase, "caracteres": len(frase), "bytes_utf8": len(frase.encode("utf-8")),
            "bytes_utf16": len(frase.encode("utf-16-le")), "bits_frase": bits(frase.encode("utf-8"))}

# ------------------------------------------------------------------ experimento 2
# Tudo com uma só porta: NÃO-E. O contador registra quantas portas cada circuito usa.
PORTAS = 0
def nao_e(a, b):
    global PORTAS; PORTAS += 1
    return 0 if (a and b) else 1
def nao(a): return nao_e(a, a)
def e(a, b): return nao(nao_e(a, b))
def ou(a, b): return nao_e(nao(a), nao(b))
def ou_excl(a, b):
    n = nao_e(a, b); return nao_e(nao_e(a, n), nao_e(b, n))
def somador_completo(a, b, vem):
    n1 = nao_e(a, b); x = nao_e(nao_e(a, n1), nao_e(b, n1))          # a OU-EXCL b, 4 portas
    n2 = nao_e(x, vem); soma = nao_e(nao_e(x, n2), nao_e(vem, n2))   # x OU-EXCL vem, 4 portas
    return soma, nao_e(n1, n2)                                       # vai um, 1 porta
def somar(x, y, largura=8):
    vem, r = 0, 0
    for i in range(largura):
        s, vem = somador_completo((x >> i) & 1, (y >> i) & 1, vem); r |= s << i
    return r, vem

def experimento_2():
    global PORTAS
    conta = {}
    for nome, f, n in (("NÃO", nao, 1), ("E", e, 2), ("OU", ou, 2), ("OU-EXCLUSIVO", ou_excl, 2)):
        PORTAS = 0; f(*([1] * n)); conta[nome] = PORTAS
    PORTAS = 0; somador_completo(1, 1, 1); conta["somador completo"] = PORTAS
    PORTAS = 0; r, vai = somar(65, 1); conta["somador de 8 bits"] = PORTAS
    for x in range(256):                       # conferência exaustiva: 65.536 somas
        for y in range(256):
            s, v = somar(x, y); assert s == (x + y) % 256 and v == (x + y) // 256
    estouro, vai2 = somar(255, 1)
    return {"portas": conta, "soma_65_1": r, "letra": chr(r), "transistores_por_nao_e": 4,
            "transistores_somador_8": conta["somador de 8 bits"] * 4, "soma_255_1": estouro, "vai_um_255_1": vai2}

# ------------------------------------------------------------------ experimento 3
# Um bit de memória: duas portas NÃO-E, cada uma alimentando a outra.
def trinco(q, nq, ligar, desligar):
    """ligar e desligar são ativos em 0. Repete até as saídas pararem de mudar."""
    for _ in range(4):
        q2 = 0 if (ligar and nq) else 1
        nq2 = 0 if (desligar and q2) else 1
        if (q2, nq2) == (q, nq): break
        q, nq = q2, nq2
    return q, nq

def experimento_3():
    q, nq, passos = 0, 1, []
    for nome, lig, des in (("repouso", 1, 1), ("ligar", 0, 1), ("repouso", 1, 1), ("repouso", 1, 1), ("desligar", 1, 0), ("repouso", 1, 1)):
        q, nq = trinco(q, nq, lig, des); passos.append({"comando": nome, "guardado": q})
    return {"passos": passos, "portas": 2, "transistores": 8,
            "bits_em_8_GB": 8 * 8 * 10 ** 9, "transistores_se_fosse_trinco": 8 * 8 * 8 * 10 ** 9}

# ------------------------------------------------------------------ experimento 4
# A letra vira pontos acesos em uma grade.
LETRA_A = ["01110", "10001", "10001", "11111", "10001", "10001", "10001"]

def experimento_4():
    acesos = sum(l.count("1") for l in LETRA_A)
    larg, alt, cores, quadros = 1920, 1080, 3, 60
    por_quadro = larg * alt * cores
    return {"linhas": LETRA_A, "pontos": 5 * 7, "acesos": acesos, "pixels_tela": larg * alt, "bytes_por_quadro": por_quadro,
            "megabytes_por_quadro": round(por_quadro / 1e6, 2), "megabytes_por_segundo": round(por_quadro * quadros / 1e6, 1),
            "milissegundos_por_quadro": round(1000 / quadros, 2), "cores_possiveis": 256 ** 3,
            "letras_5x7_na_tela": (larg // 6) * (alt // 8)}

# ------------------------------------------------------------------ experimento 5
# Um processador, três programas: o sistema operacional reveza em fatias de tempo.
def revezar(tarefas, fatia, tecla_em=None):
    """tarefas: {nome: milissegundos de trabalho}. Devolve a ordem de execução e os instantes de término."""
    resta = dict(tarefas); t, trocas, fim, linha, fila = 0, 0, {}, [], list(tarefas)
    tecla_atendida = None
    while fila:
        nome = fila.pop(0); usa = min(fatia, resta[nome])
        if tecla_em is not None and tecla_atendida is None and t <= tecla_em < t + usa:
            tecla_atendida = tecla_em                    # a interrupção é atendida na hora, no meio da fatia
        linha.append((nome, t, t + usa)); t += usa; resta[nome] -= usa
        if resta[nome] > 0: fila.append(nome)
        else: fim[nome] = t
        if fila and fila[0] != nome: trocas += 1   # só conta quando o próximo programa é outro
    return {"linha": linha, "fim": fim, "trocas": trocas, "total": t, "tecla_atendida": tecla_atendida}

def experimento_5():
    tarefas = {"editor": 30, "música": 60, "cópia de arquivo": 90}
    rev = revezar(tarefas, FATIA, tecla_em=47)
    seguido = revezar(tarefas, 10 ** 6)
    fim_da_fatia = next(b for n, a, b in rev["linha"] if a <= 47 < b) - 47
    fim_do_programa = next(b for n, a, b in seguido["linha"] if a <= 47 < b) - 47
    comeco = {n: next(a for m, a, b in rev["linha"] if m == n) for n in tarefas}
    comeco_seq = {n: next(a for m, a, b in seguido["linha"] if m == n) for n in tarefas}
    return {"tarefas": tarefas, "fatia": FATIA, "com_revezamento": rev, "em_sequencia": seguido, "comeco": comeco, "comeco_em_sequencia": comeco_seq,
            "espera_ate_o_fim_da_fatia": fim_da_fatia, "espera_ate_o_fim_do_programa": fim_do_programa}

# ------------------------------------------------------------------ experimento 6
# Um disco de 16 blocos de 4.096 bytes e uma tabela que diz de quem é cada bloco.
BLOCO, N_BLOCOS = opcao("--bloco", 4096, int), opcao("--blocos", 16, int)

class Disco:
    def __init__(self): self.dono = [None] * N_BLOCOS; self.tamanho = {}
    def gravar(self, nome, n_bytes):
        precisa = max(1, -(-n_bytes // BLOCO)); livres = [i for i, d in enumerate(self.dono) if d is None]
        if len(livres) < precisa: return False
        for i in livres[:precisa]: self.dono[i] = nome
        self.tamanho[nome] = n_bytes; return True
    def apagar(self, nome):
        self.dono = [None if d == nome else d for d in self.dono]; del self.tamanho[nome]
    def blocos(self, nome): return [i for i, d in enumerate(self.dono) if d == nome]
    def pedacos(self, nome):
        b = self.blocos(nome); return 1 + sum(1 for x, y in zip(b, b[1:]) if y != x + 1)

def experimento_6():
    d = Disco(); passos = []
    def foto(acao): passos.append({"acao": acao, "mapa": [x or "" for x in d.dono]})
    d.gravar("carta.txt", 10); foto("gravar carta.txt, 10 bytes")
    d.gravar("foto.jpg", 14000); foto("gravar foto.jpg, 14.000 bytes")
    d.gravar("notas.txt", 5000); foto("gravar notas.txt, 5.000 bytes")
    d.apagar("foto.jpg"); foto("apagar foto.jpg")
    d.gravar("video.mp4", 30000); foto("gravar video.mp4, 30.000 bytes")
    ocupado = sum(1 for x in d.dono if x) * BLOCO; util = sum(d.tamanho.values()); livres = d.dono.count(None)
    cheio = d.gravar("grande.zip", 6 * BLOCO)
    return {"passos": passos, "blocos_carta": len(d.blocos("carta.txt")), "desperdicio_carta": BLOCO - 10,
            "blocos_video": d.blocos("video.mp4"), "pedacos_video": d.pedacos("video.mp4"),
            "bytes_uteis": util, "bytes_ocupados": ocupado, "livres": livres, "coube_grande": cheio}

def medir():
    """Três medições reais, que variam de máquina para máquina."""
    import os, tempfile, time
    dados = os.urandom(1024 * 1024) * 64                      # 64 MB
    t = time.perf_counter(); copia = bytearray(dados); memoria = time.perf_counter() - t
    with tempfile.NamedTemporaryFile(dir=".", delete=False) as f:
        nome = f.name; t = time.perf_counter(); f.write(dados); f.flush(); os.fsync(f.fileno()); disco = time.perf_counter() - t
    os.remove(nome)
    n = 200_000
    t = time.perf_counter()
    for _ in range(n): pass
    vazio = time.perf_counter() - t
    t = time.perf_counter()
    for _ in range(n): os.getppid()
    chamada = (time.perf_counter() - t - vazio) / n
    return {"copiar_64_MB_na_memoria_s": round(memoria, 4), "gravar_64_MB_no_disco_s": round(disco, 4),
            "razao_disco_memoria": round(disco / memoria, 1), "uma_chamada_de_sistema_microssegundos": round(chamada * 1e6, 3)}

def main():
    r = {f"e{i}": f() for i, f in enumerate((experimento_1, experimento_2, experimento_3, experimento_4, experimento_5, experimento_6), 1)}
    so = opcao("--so", 0, int)
    if so in (0, 1):
        e = r["e1"]; print("Experimento 1 · texto em bits")
        for c, v in e["letras"].items(): print(f"  {c!r}: código {v['codigo']:>6} | {v['bytes']} byte(s) | {v['bits']}")
        print(f"  {e['frase']!r}: {e['caracteres']} caracteres, {e['bytes_utf8']} bytes em UTF-8, {e['bytes_utf16']} em UTF-16")
    if so in (0, 2):
        e = r["e2"]; print("Experimento 2 · circuitos feitos só de portas NÃO-E")
        print(f"  portas por circuito: {e['portas']}")
        print(f"  65 + 1 = {e['soma_65_1']} → {e['letra']!r}; 255 + 1 = {e['soma_255_1']}, vai um {e['vai_um_255_1']}; transistores no somador de 8 bits: {e['transistores_somador_8']}")
    if so in (0, 3):
        e = r["e3"]; print("Experimento 3 · um bit de memória"); print("  " + " → ".join(f"{p['comando']}: {p['guardado']}" for p in e["passos"]))
    if so in (0, 4):
        e = r["e4"]; print("Experimento 4 · a letra na tela")
        for l in e["linhas"]: print("  " + l.replace("1", "█").replace("0", "·"))
        print(f"  {e['acesos']} pontos acesos em {e['pontos']}; tela: {e['pixels_tela']} pixels, {e['megabytes_por_quadro']} MB por quadro, {e['megabytes_por_segundo']} MB por segundo")
    if so in (0, 5):
        e = r["e5"]; print("Experimento 5 · revezamento de três programas")
        print(f"  com fatias de {e['fatia']} ms: término {e['com_revezamento']['fim']}, {e['com_revezamento']['trocas']} trocas")
        print(f"  em sequência: término {e['em_sequencia']['fim']}; começo de cada um: {e['comeco_em_sequencia']}")
        print(f"  tecla aos 47 ms: atendida na hora com interrupção; sem ela, {e['espera_ate_o_fim_da_fatia']} ms até o fim da fatia ou {e['espera_ate_o_fim_do_programa']} ms até o fim do programa")
    if so in (0, 6):
        e = r["e6"]; print("Experimento 6 · arquivos em blocos")
        for p in e["passos"]: print(f"  {p['acao']:34} " + "".join((x[0] if x else ".") for x in p["mapa"]))
        print(f"  carta: {e['blocos_carta']} bloco, {e['desperdicio_carta']} bytes sem uso; vídeo nos blocos {e['blocos_video']} ({e['pedacos_video']} pedaços); úteis {e['bytes_uteis']}, ocupados {e['bytes_ocupados']}; livres {e['livres']}; coube mais um de 6 blocos? {e['coube_grande']}")
    if not MUDOU:
        json.dump(r, open("lab_computador.json", "w"), ensure_ascii=False, indent=1)
    if "--medir" in sys.argv:
        print("Medições neste computador (variam de máquina para máquina):", medir())
    if "--meu" in sys.argv:
        import os, platform, shutil
        t = shutil.disk_usage(".")
        print("Este computador:", platform.system(), platform.machine(), "|", os.cpu_count(), "núcleos visíveis | disco:", round(t.total / 1e9), "GB, livres", round(t.free / 1e9), "GB | ordem dos bytes:", sys.byteorder)

if __name__ == "__main__":
    main()
