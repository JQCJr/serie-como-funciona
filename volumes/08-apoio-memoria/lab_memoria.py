"""Simulações e medições do guia Como funciona a memória de um computador.

Série Como funciona, volume 8. Python 3, só biblioteca padrão.
Comandos: cache, pages, hamming, ssd, queue, bytes, table, ai, ceiling, save.
"""
import argparse
import os
import random
import sys
import tempfile

GIB = 1024 ** 3
BLOCOS = (0, 4, 0, 4, 1, 5, 1, 5)
CAPACIDADE_BYTES = 16 * GIB
RESERVA_BYTES = 3 * GIB // 2
PESOS_BYTES = 7_000_000_000 * 2


def positivo(texto):
    valor = int(texto)
    if valor <= 0:
        raise argparse.ArgumentTypeError("informe um inteiro maior que zero")
    return valor


# ---------------------------------------------------------------- cache
def simular_cache(vias, blocos=BLOCOS):
    """Cada lista é um conjunto em ordem da linha mais antiga à mais recente."""
    conjuntos = [[] for _ in range(4 // vias)]
    for bloco in blocos:
        indice = bloco % len(conjuntos)
        linhas = conjuntos[indice]
        acerto = bloco in linhas
        if acerto:
            linhas.remove(bloco)
        elif len(linhas) == vias:
            linhas.pop(0)
        linhas.append(bloco)
        yield bloco, indice, acerto, tuple(tuple(c) for c in conjuntos)


# -------------------------------------------------------------- paginas
def simular_paginas(quadros, refs, politica="lru"):
    """Devolve (página, acerto, residentes) para cada referência."""
    residentes = []
    for pagina in refs:
        acerto = pagina in residentes
        if acerto:
            if politica == "lru":
                residentes.remove(pagina)
                residentes.append(pagina)
        else:
            if len(residentes) == quadros:
                residentes.pop(0)
            residentes.append(pagina)
        yield pagina, acerto, tuple(residentes)


# -------------------------------------------------------------- hamming
GRUPOS = {1: (1, 3, 5, 7), 2: (2, 3, 6, 7), 4: (4, 5, 6, 7)}


def codificar(dados):
    """Quatro bits de dados nas posições 3, 5, 6 e 7; paridade par em 1, 2 e 4."""
    palavra = [0] * 8                      # índice 0 não é usado
    for posicao, bit in zip((3, 5, 6, 7), dados):
        palavra[posicao] = bit
    for peso, grupo in GRUPOS.items():
        palavra[peso] = sum(palavra[p] for p in grupo if p != peso) % 2
    return palavra[1:]


def sindrome(palavra):
    falhas = [peso for peso, grupo in GRUPOS.items()
              if sum(palavra[p - 1] for p in grupo) % 2]
    return falhas, sum(falhas)


# ------------------------------------------------------------------ ssd
def simular_ssd(ocupacao, blocos=64, paginas=32, voltas=20, semente=7):
    """Regravações aleatórias com coleta gulosa. Devolve (host, nand, apagamentos)."""
    gerador = random.Random(semente)
    logicas = int(ocupacao * blocos * paginas)
    onde = [None] * logicas                 # página lógica -> (bloco, posição)
    conteudo = [[None] * paginas for _ in range(blocos)]
    validas = [0] * blocos
    usadas = [0] * blocos                   # posições já programadas no bloco
    livres = list(range(blocos))
    estado = {"ativo": livres.pop(), "nand": 0, "apagados": 0}

    def programar(logica):
        if usadas[estado["ativo"]] == paginas:
            estado["ativo"] = livres.pop()
        bloco = estado["ativo"]
        antigo = onde[logica]
        if antigo is not None:
            conteudo[antigo[0]][antigo[1]] = None
            validas[antigo[0]] -= 1
        conteudo[bloco][usadas[bloco]] = logica
        onde[logica] = (bloco, usadas[bloco])
        usadas[bloco] += 1
        validas[bloco] += 1
        estado["nand"] += 1

    def coletar():
        while len(livres) < 2:
            cheios = [b for b in range(blocos)
                      if b != estado["ativo"] and b not in livres and usadas[b] == paginas]
            vitima = min(cheios, key=lambda b: validas[b])
            for logica in [l for l in conteudo[vitima] if l is not None]:
                programar(logica)
            conteudo[vitima] = [None] * paginas
            usadas[vitima] = 0
            validas[vitima] = 0
            estado["apagados"] += 1
            livres.insert(0, vitima)

    for logica in range(logicas):           # preenchimento inicial
        coletar()
        programar(logica)
    estado["nand"] = 0
    estado["apagados"] = 0
    host = voltas * logicas
    for _ in range(host):
        coletar()
        programar(gerador.randrange(logicas))
    return host, estado["nand"], estado["apagados"]


# ----------------------------------------------------------------- fila
def simular_fila(copia, calculo, imagens, buffers):
    """Uma cópia e um cálculo por vez. O buffer é liberado ao fim do cálculo."""
    fim_copia = fim_calculo = 0
    liberacoes = []                         # instantes em que cada buffer fica livre
    linhas = []
    for n in range(1, imagens + 1):
        livre_em = 0 if len(liberacoes) < buffers else liberacoes[n - 1 - buffers]
        inicio_copia = max(fim_copia, livre_em)
        fim_copia = inicio_copia + copia
        inicio_calculo = max(fim_copia, fim_calculo)
        fim_calculo = inicio_calculo + calculo
        liberacoes.append(fim_calculo)
        linhas.append((n, inicio_copia, fim_copia, inicio_calculo, fim_calculo))
    return linhas


# ---------------------------------------------------------------- tabela
def decompor(endereco):
    """Índices de uma tabela de quatro níveis com páginas de 4 KiB (48 bits)."""
    deslocamento = endereco & 0xFFF
    indices = [(endereco >> (12 + 9 * nivel)) & 0x1FF for nivel in (3, 2, 1, 0)]
    return indices, deslocamento


# ------------------------------------------------------------------- ia
def orcamento(tokens, lote, cabecas_kv):
    kv = lote * tokens * 2 * 32 * cabecas_kv * 128 * 2
    return PESOS_BYTES, kv


# --------------------------------------------------------------- salvar
def salvar_com_seguranca(caminho, dados):
    """Substitui o arquivo de modo que um leitor veja a versão antiga ou a nova."""
    pasta = os.path.dirname(os.path.abspath(caminho))
    descritor, temporario = tempfile.mkstemp(dir=pasta, prefix=".tmp-")
    passos = []
    try:
        with os.fdopen(descritor, "wb") as arquivo:
            arquivo.write(dados)
            arquivo.flush()                 # buffer da biblioteca -> sistema
            os.fsync(arquivo.fileno())      # sistema -> dispositivo
        passos.append("temporário escrito e sincronizado")
        os.replace(temporario, caminho)     # troca atômica do nome
        passos.append("nome substituído")
        if hasattr(os, "O_DIRECTORY"):
            pasta_fd = os.open(pasta, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(pasta_fd)          # persiste a entrada do diretório
            finally:
                os.close(pasta_fd)
            passos.append("diretório sincronizado")
        else:
            passos.append("diretório: sincronização indisponível neste sistema")
    except BaseException:
        if os.path.exists(temporario):
            os.remove(temporario)
        raise
    return passos


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modos = parser.add_subparsers(dest="modo", required=True)
    cache = modos.add_parser("cache", help="quatro linhas, substituição LRU")
    cache.add_argument("--ways", dest="vias", type=int, choices=(1, 2, 4), default=1)
    cache.add_argument("--blocks", dest="blocos", nargs="+", type=int, default=BLOCOS,
                       help="números dos blocos na ordem dos acessos")
    pag = modos.add_parser("pages", help="quadros de RAM com LRU ou FIFO")
    pag.add_argument("--frames", dest="quadros", type=positivo, default=2)
    pag.add_argument("--refs", nargs="+", default=list("ABCABC"))
    pag.add_argument("--policy", dest="politica", choices=("lru", "fifo"), default="lru")
    ham = modos.add_parser("hamming", help="código de sete bits com correção")
    ham.add_argument("--data", dest="dados", default="1011")
    ham.add_argument("--error", dest="erro", nargs="*", type=int, default=[6],
                     help="posições de 1 a 7 a inverter")
    ssd = modos.add_parser("ssd", help="amplificação de escrita e ocupação")
    ssd.add_argument("--occupancy", dest="ocupacao", nargs="+", type=float, default=[0.5, 0.7, 0.8, 0.9])
    ssd.add_argument("--seed", dest="semente", type=int, default=7)
    fila = modos.add_parser("queue", help="cópia e cálculo sobrepostos")
    fila.add_argument("--copy", dest="copia", type=positivo, default=4)
    fila.add_argument("--compute", dest="calculo", type=positivo, default=6)
    fila.add_argument("--images", dest="imagens", type=positivo, default=3)
    fila.add_argument("--buffers", type=positivo, default=2)
    byt = modos.add_parser("bytes", help="ordem dos bytes de um inteiro")
    byt.add_argument("--value", dest="valor", type=int, default=258)
    tab = modos.add_parser("table", help="índices de uma tabela de quatro níveis")
    tab.add_argument("--address", dest="endereco", type=lambda t: int(t, 0), default=12308)
    ia = modos.add_parser("ai", help="weights e cache KV em inferência")
    ia.add_argument("--tokens", type=positivo, default=8192)
    ia.add_argument("--batch", dest="lote", type=positivo, default=2)
    ia.add_argument("--kv-heads", dest="cabecas_kv", type=positivo, default=8)
    teto = modos.add_parser("ceiling", help="tokens por segundo que a banda permite")
    teto.add_argument("--bandwidth", dest="banda", type=float, default=44.8, help="GB/s")
    sal = modos.add_parser("save", help="grava um arquivo de ensaio com o protocolo")
    sal.add_argument("--folder", dest="pasta", default=None, help="padrão: pasta temporária nova")
    args = parser.parse_args()

    if args.modo == "cache":
        if any(bloco < 0 for bloco in args.blocos):
            cache.error("use números de bloco maiores ou iguais a zero")
        acertos = 0
        for bloco, indice, acerto, estado in simular_cache(args.vias, args.blocos):
            acertos += int(acerto)
            resultado = "acerto" if acerto else "falta"
            print(f"Bloco {bloco}, conjunto {indice}, {resultado}. Estado: {estado}")
        print(f"Acertos: {acertos}. Faltas: {len(args.blocos) - acertos}.")
    elif args.modo == "pages":
        faltas = 0
        for pagina, acerto, residentes in simular_paginas(args.quadros, args.refs, args.politica):
            faltas += int(not acerto)
            print(f"Página {pagina}: {'acerto' if acerto else 'falta '}  residentes: {' '.join(residentes)}")
        print(f"Faltas: {faltas} em {len(args.refs)} referências, {args.quadros} quadros, {args.politica.upper()}.")
    elif args.modo == "hamming":
        if len(args.dados) != 4 or set(args.dados) - set("01"):
            ham.error("informe quatro bits, por exemplo 1011")
        if any(not 1 <= p <= 7 for p in args.erro):
            ham.error("as posições vão de 1 a 7")
        palavra = codificar([int(b) for b in args.dados])
        print(f"Dados {args.dados} nas posições 3, 5, 6 e 7.")
        print(f"Palavra gravada (posições 1 a 7): {''.join(map(str, palavra))}")
        lida = list(palavra)
        for posicao in args.erro:
            lida[posicao - 1] ^= 1
        print(f"Palavra lida, com inversão em {args.erro or 'nenhuma posição'}: {''.join(map(str, lida))}")
        falhas, aponta = sindrome(lida)
        print(f"Verificações que falham: {falhas or 'nenhuma'}. Soma das posições: {aponta}.")
        if aponta:
            lida[aponta - 1] ^= 1
        print(f"Depois da correção: {''.join(map(str, lida))}")
        print("Igual à gravada." if lida == palavra else
              "DIFERENTE da gravada: o código de sete bits só corrige uma inversão.")
    elif args.modo == "ssd":
        print("64 blocos de 32 páginas, regravação aleatória, coleta do bloco com menos páginas válidas.")
        print("Ocupação  escritas do host  programações na NAND  amplificação  apagamentos")
        for ocupacao in args.ocupacao:
            if not 0.05 <= ocupacao <= 0.95:
                ssd.error("use ocupações entre 0.05 e 0.95")
            host, nand, apagados = simular_ssd(ocupacao, semente=args.semente)
            print(f"{ocupacao:8.2f}  {host:16d}  {nand:20d}  {nand / host:12.2f}  {apagados:11d}")
    elif args.modo == "queue":
        linhas = simular_fila(args.copia, args.calculo, args.imagens, args.buffers)
        print(f"Cópia {args.copia} ms, cálculo {args.calculo} ms, {args.buffers} buffer(s).")
        for n, c0, c1, k0, k1 in linhas:
            print(f"Imagem {n}: cópia {c0:3d} a {c1:3d} ms, cálculo {k0:3d} a {k1:3d} ms")
        print(f"Último resultado em {linhas[-1][4]} ms. Em série: {args.imagens * (args.copia + args.calculo)} ms.")
    elif args.modo == "bytes":
        if not 0 <= args.valor < 65536:
            byt.error("use um valor de 0 a 65535")
        pequeno = args.valor.to_bytes(2, "little")
        grande = args.valor.to_bytes(2, "big")
        print(f"Valor {args.valor} = 0x{args.valor:04x} em 16 bits.")
        print(f"Little-endian, do endereço mais baixo ao mais alto: {pequeno.hex(' ')}")
        print(f"Big-endian,    do endereço mais baixo ao mais alto: {grande.hex(' ')}")
        print(f"Lido com a convenção trocada: {int.from_bytes(pequeno, 'big')}")
        print(f"Esta máquina é {sys.byteorder}-endian.")
    elif args.modo == "table":
        if not 0 <= args.endereco < 1 << 48:
            tab.error("use um endereço de 0 a 2**48 - 1")
        indices, deslocamento = decompor(args.endereco)
        print(f"Endereço virtual {args.endereco} = {args.endereco:#014x}")
        for nivel, indice in zip((4, 3, 2, 1), indices):
            print(f"Nível {nivel}: entrada {indice:3d} de 512")
        print(f"Deslocamento na página de 4 KiB: {deslocamento}")
        print(f"Página virtual {args.endereco >> 12}. Com página de 2 MiB, deslocamento {args.endereco & 0x1FFFFF}.")
    elif args.modo == "ai":
        pesos, kv = orcamento(args.tokens, args.lote, args.cabecas_kv)
        total = (pesos + kv) / GIB
        reserva = RESERVA_BYTES / GIB
        print(f"Weights: {pesos} bytes ({pesos/GIB:.2f} GiB)")
        print(f"Cache KV: {kv} bytes ({kv/GIB:.2f} GiB)")
        print(f"Weights + KV: {total:.2f} GiB")
        print(f"Com reserva de {reserva} GiB: {total + reserva:.2f} GiB")
        saldo = CAPACIDADE_BYTES - pesos - kv - RESERVA_BYTES
        print(f"Saldo sobre 16 GiB com reserva: {saldo:+d} bytes")
        bytes_por_posicao_do_lote = kv // args.tokens
        limite, sobra = divmod(CAPACIDADE_BYTES - pesos - RESERVA_BYTES,
                               bytes_por_posicao_do_lote)
        print(f"Limite com a reserva: {limite} tokens por sequência.")
        print(f"Espaço ainda livre no limite: {sobra} bytes.")
    elif args.modo == "ceiling":
        if args.banda <= 0:
            teto.error("informe uma banda positiva")
        print(f"Banda sustentada: {args.banda} GB/s. Cada token lê todos os weights uma vez.")
        for nome, tamanho in (("16 bits por weight", PESOS_BYTES), ("4 bits por weight", PESOS_BYTES // 4)):
            print(f"{nome}: {tamanho / 1e9:.1f} GB, teto de {args.banda * 1e9 / tamanho:.1f} tokens/s")
    else:
        pasta = args.pasta or tempfile.mkdtemp(prefix="lab-memoria-")
        caminho = os.path.join(pasta, "foto.bin")
        for versao, tom in ((1, 42), (2, 43)):
            dados = bytes([0] * 17 + [tom] + [0] * 14)
            for passo in salvar_com_seguranca(caminho, dados):
                print(f"Versão {versao}: {passo}")
            with open(caminho, "rb") as arquivo:
                print(f"Versão {versao}: posição 17 lida do arquivo = {arquivo.read()[17]}")
        sobras = [n for n in os.listdir(pasta) if n.startswith(".tmp-")]
        print(f"Arquivo de ensaio: {caminho}")
        print(f"Temporários restantes na pasta: {len(sobras)}")


if __name__ == "__main__":
    main()
