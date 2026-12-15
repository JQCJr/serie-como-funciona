"""Contas e simulações do guia Eletrônica básica para IA.

Série Como funciona, volume 6. Python 3, só biblioteca padrão.
Comandos: rc, divider, led, nand, power, buck, decoupling, adc, alias,
pdm, mac, detector, train, ceiling.
"""
import argparse
import builtins
import math
import random
import re


def print(*partes):
    """Imprime com vírgula decimal, como nas páginas do guia."""
    builtins.print(re.sub(r"(?<=\d)\.(?=\d)", ",", " ".join(str(p) for p in partes)))

E12 = (10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82)


def eng(valor, unidade):
    """Número com prefixo de engenharia e vírgula decimal."""
    if valor == 0:
        return f"0 {unidade}"
    for fator, prefixo in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")):
        if abs(valor) >= fator * 0.9995:
            return f"{valor / fator:.3g} {prefixo}{unidade}".replace(".", ",")
    return f"{valor:.3g} {unidade}".replace(".", ",")


def comercial_acima(r):
    """Menor valor da série E12 maior ou igual a r."""
    decada = 10 ** math.floor(math.log10(r)) / 10
    for d in (decada, decada * 10):
        for base in E12:
            if base * d >= r * (1 - 1e-9):
                return base * d
    raise ValueError(r)


# ------------------------------------------------------------------ nand
def nand_cmos(a, b):
    """Avalia as duas redes de chaves. Devolve (saída, pMOS que conduzem, nMOS em série conduz)."""
    sobe = [nome for nome, entrada in (("pMOS de A", a), ("pMOS de B", b)) if entrada == 0]
    desce = a == 1 and b == 1
    assert bool(sobe) != desce              # nunca as duas redes, nunca nenhuma
    return (0 if desce else 1), sobe, desce


# ------------------------------------------------------------------ buck
def buck(vin, vout, indutancia, frequencia, carga, ciclos=4, passos=100):
    """Corrente no indutor em regime, com chaves ideais e saída fixa em vout."""
    d = vout / vin
    periodo = 1 / frequencia
    ondulacao = (vin - vout) * d * periodo / indutancia
    corrente = carga - ondulacao / 2
    pontos = []
    for c in range(ciclos):
        for k in range(passos):
            t = (c + k / passos) * periodo
            pontos.append((t, corrente))
            ligada = min(1.0, max(0.0, d * passos - k))   # fração deste passo com a chave superior ligada
            passo = periodo / passos
            if 0 < ligada < 1:                             # a troca de chave cai dentro do passo: registra o pico
                pontos.append(((c + d) * periodo, corrente + (vin - vout) / indutancia * passo * ligada))
            corrente += (ligada * (vin - vout) - (1 - ligada) * vout) / indutancia * passo
    pontos.append((ciclos * periodo, corrente))
    return d, ondulacao, pontos


# ------------------------------------------------------------------- adc
def adc(tensao, bits, vref):
    """Conversor ideal que arredonda para baixo e satura nos extremos."""
    niveis = 2 ** bits
    return max(0, min(niveis - 1, int(tensao / vref * niveis)))


# ------------------------------------------------------------------- pdm
def pdm(valores):
    """Modulador sigma-delta de primeira ordem. Entradas entre -1 e 1; saída em bits."""
    integrador, saida, bits = 0.0, 1.0, []
    for x in valores:
        integrador += x - saida
        saida = 1.0 if integrador >= 0 else -1.0
        bits.append(1 if saida > 0 else 0)
    return bits


def pcm(bits, bloco):
    """Conta os uns de cada bloco e devolve amostras entre -1 e 1."""
    return [2 * sum(bits[i:i + bloco]) / bloco - 1 for i in range(0, len(bits) - bloco + 1, bloco)]


# -------------------------------------------------------------- detector
ESCALA = 0.25


def caracteristicas(janela, referencia=1200):
    """Média dos valores absolutos e pico, normalizados e quantizados com escala 0,25."""
    absolutos = [abs(v) / referencia for v in janela]
    media, pico = sum(absolutos) / len(absolutos), max(absolutos)
    return media, pico, int(media / ESCALA + 0.5), int(pico / ESCALA + 0.5)


def decidir(a, b, pesos=(2, -1), limiar=2):
    acumulador = [0]
    for codigo, peso in zip((a, b), pesos):
        acumulador.append(acumulador[-1] + peso * codigo)
    return acumulador, acumulador[-1] >= limiar


def janela_sintetica(gerador, anormal, n=16):
    """Anormal: vibração sustentada. Normal: fundo fraco, às vezes com um estalo isolado."""
    if anormal:
        amplitude = gerador.uniform(350, 1150)
        return [amplitude * math.sin(2 * math.pi * (k / 5.3 + gerador.random() * 0.05)) + gerador.gauss(0, 60) for k in range(n)]
    janela = [gerador.gauss(0, gerador.uniform(40, 260)) for _ in range(n)]
    if gerador.random() < 0.45:
        for _ in range(gerador.choice((1, 1, 2))):
            janela[gerador.randrange(n)] = gerador.choice((-1, 1)) * gerador.uniform(500, 1200)
    return janela


def conjunto(semente, quantidade):
    gerador = random.Random(semente)
    dados = []
    for i in range(quantidade):
        anormal = i % 2 == 0
        _, _, a, b = caracteristicas(janela_sintetica(gerador, anormal))
        dados.append((a, b, anormal))
    return dados


def avaliar(dados, pesos, limiar):
    vp = sum(1 for a, b, r in dados if r and decidir(a, b, pesos, limiar)[1])
    fn = sum(1 for a, b, r in dados if r and not decidir(a, b, pesos, limiar)[1])
    fp = sum(1 for a, b, r in dados if not r and decidir(a, b, pesos, limiar)[1])
    vn = len(dados) - vp - fn - fp
    return vp, fn, fp, vn


def treinar(dados, epocas=60, semente=3):
    """Perceptron com weights inteiros; guarda a melhor regra vista no treino."""
    gerador = random.Random(semente)
    w1 = w2 = vies = 0
    melhor = (-1, (0, 0), 0)
    ordem = list(dados)
    for _ in range(epocas):
        gerador.shuffle(ordem)
        for a, b, rotulo in ordem:
            previsto = w1 * a + w2 * b + vies >= 0
            if previsto != rotulo:
                sinal = 1 if rotulo else -1
                w1, w2, vies = w1 + sinal * a, w2 + sinal * b, vies + sinal
        vp, fn, fp, vn = avaliar(dados, (w1, w2), -vies)
        if vp + vn > melhor[0]:
            melhor = (vp + vn, (w1, w2), -vies)
    return melhor[1], melhor[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modos = parser.add_subparsers(dest="modo", required=True)
    p = modos.add_parser("rc", help="carga de um capacitor por um resistor")
    p.add_argument("--r", type=float, default=10e3); p.add_argument("--c", type=float, default=1e-6); p.add_argument("--v", type=float, default=3.0)
    p = modos.add_parser("divider", help="divisor de tensão com carga")
    p.add_argument("--vin", type=float, default=3.0); p.add_argument("--r1", type=float, default=10e3); p.add_argument("--r2", type=float, default=10e3)
    p.add_argument("--rl", type=float, nargs="*", default=[10e3, 1e3, 1e6])
    p = modos.add_parser("led", help="resistor em série para um LED")
    p.add_argument("--v", type=float, default=3.3); p.add_argument("--vf", type=float, default=2.0); p.add_argument("--i", type=float, default=0.005)
    modos.add_parser("nand", help="NAND CMOS como duas redes de chaves")
    p = modos.add_parser("power", help="potência dinâmica de um chip")
    p.add_argument("--c", type=float, default=1e-6, help="capacitância total comutável, em farads")
    p.add_argument("--v", type=float, nargs="+", default=[0.8, 1.0]); p.add_argument("--f", type=float, default=2e9); p.add_argument("--activity", dest="atividade", type=float, default=0.1)
    p = modos.add_parser("buck", help="ondulação de corrente de um conversor abaixador")
    p.add_argument("--vin", type=float, default=5.0); p.add_argument("--vout", type=float, default=1.2); p.add_argument("--l", type=float, default=10e-6)
    p.add_argument("--f", type=float, default=1e6); p.add_argument("--load", dest="carga", type=float, default=0.5)
    p = modos.add_parser("decoupling", help="queda de tensão em um degrau de corrente")
    p.add_argument("--di", type=float, default=0.2); p.add_argument("--dt", type=float, default=1e-6); p.add_argument("--c", type=float, nargs="+", default=[10e-6, 1e-6, 100e-6])
    p = modos.add_parser("adc", help="código de um conversor ideal")
    p.add_argument("--bits", type=int, default=3); p.add_argument("--vref", type=float, default=1.0); p.add_argument("--v", type=float, nargs="+", default=[0.0, 0.3, 0.62, 0.99, 1.2])
    p = modos.add_parser("alias", help="frequência aparente depois do sampling")
    p.add_argument("--fs", type=float, default=8000); p.add_argument("--f", type=float, default=5000)
    p = modos.add_parser("pdm", help="densidade de pulsos e redução da taxa")
    p.add_argument("--level", dest="nivel", type=float, default=0.5); p.add_argument("--bits", type=int, default=64); p.add_argument("--block", dest="bloco", type=int, default=16)
    p = modos.add_parser("mac", help="multiplicar e acumular, passo a passo")
    p.add_argument("--inputs", dest="entradas", type=int, nargs="+", default=[3, 4]); p.add_argument("--weights", dest="pesos", type=int, nargs="+", default=[2, -1])
    p.add_argument("--bias", dest="vies", type=int, default=-3); p.add_argument("--scale", dest="escala", type=float, default=0.125)
    p = modos.add_parser("detector", help="das amostras à decisão")
    p.add_argument("--window", dest="janela", type=float, nargs="+", default=None)
    p = modos.add_parser("train", help="regra escolhida à mão contra regra aprendida")
    p.add_argument("--seed", dest="semente", type=int, default=11)
    p = modos.add_parser("ceiling", help="teto de operações por segundo")
    p.add_argument("--bandwidth", dest="banda", type=float, default=2.0, help="GB/s"); p.add_argument("--peak", dest="pico", type=float, default=12.0, help="bilhões de operações/s")
    p.add_argument("--intensity", dest="intensidade", type=float, nargs="+", default=[1, 4, 6, 10])
    args = parser.parse_args()

    if args.modo == "rc":
        tau = args.r * args.c
        print(f"R = {eng(args.r, 'Ω')}, C = {eng(args.c, 'F')}, constante de tempo = {eng(tau, 's')}")
        for k in (0, 1, 2, 3, 5):
            v = args.v * (1 - math.exp(-k))
            print(f"t = {k} τ = {eng(k * tau, 's'):>8}   Vc = {v:.3f} V   ({100 * v / args.v:5.1f}% do final)   corrente = {eng((args.v - v) / args.r, 'A')}")
        print(f"Descarga a partir de {args.v:g} V: após 1 τ restam {args.v * math.exp(-1):.3f} V.")
    elif args.modo == "divider":
        print(f"Vin = {args.vin:g} V, R1 = {eng(args.r1, 'Ω')}, R2 = {eng(args.r2, 'Ω')}")
        vazio = args.vin * args.r2 / (args.r1 + args.r2)
        print(f"Sem carga:        ramo inferior   {eng(args.r2, 'Ω'):>9}  Vout = {vazio:.3f} V  corrente em R1 = {eng(args.vin / (args.r1 + args.r2), 'A')}")
        for rl in args.rl:
            par = args.r2 * rl / (args.r2 + rl)
            vout = args.vin * par / (args.r1 + par)
            print(f"RL = {eng(rl, 'Ω'):>9}:   ramo inferior   {eng(par, 'Ω'):>9}  Vout = {vout:.3f} V  corrente em R1 = {eng((args.vin - vout) / args.r1, 'A')}  queda de {100 * (1 - vout / vazio):.1f}%")
    elif args.modo == "led":
        if args.v <= args.vf:
            print("A fonte não supera a queda do LED: o modelo de queda fixa prevê corrente zero.")
            return
        ideal = (args.v - args.vf) / args.i
        usado = comercial_acima(ideal)
        corrente = (args.v - args.vf) / usado
        print(f"Resistor calculado: {ideal:.0f} Ω. Valor comercial igual ou acima (série E12): {usado:.0f} Ω.")
        print(f"Com {usado:.0f} Ω: corrente {eng(corrente, 'A')}, potência no resistor {eng((args.v - args.vf) * corrente, 'W')}, potência no LED {eng(args.vf * corrente, 'W')}.")
    elif args.modo == "nand":
        print("A B | Y | rede que conduz")
        for a in (0, 1):
            for b in (0, 1):
                y, sobe, desce = nand_cmos(a, b)
                rede = "dois nMOS em série, até o retorno" if desce else " e ".join(sobe) + ", até a alimentação"
                print(f"{a} {b} | {y} | {rede}")
    elif args.modo == "power":
        print(f"C comutável {eng(args.c, 'F')}, frequência {eng(args.f, 'Hz')}, atividade {args.atividade:g}")
        base = None
        for v in args.v:
            potencia = args.atividade * args.c * v * v * args.f
            base = base or potencia
            print(f"V = {v:.2f} V: energia por transição completa {eng(args.c * v * v, 'J')}, potência dinâmica {potencia:.1f} W ({potencia / base:.2f} × a primeira)")
    elif args.modo == "buck":
        d, ondulacao, pontos = buck(args.vin, args.vout, args.l, args.f, args.carga)
        periodo = 1 / args.f
        print(f"Vin {args.vin:g} V, Vout {args.vout:g} V, L {eng(args.l, 'H')}, {eng(args.f, 'Hz')}, carga {args.carga:g} A")
        print(f"Fração ligada D = {d:.3f}. Chave superior ligada por {eng(d * periodo, 's')} de cada {eng(periodo, 's')}.")
        print(f"Subida: {eng((args.vin - args.vout) / args.l, 'A/s')}. Descida: {eng(args.vout / args.l, 'A/s')}.")
        print(f"Ondulação de corrente, pico a pico: {eng(ondulacao, 'A')}")
        correntes = [i for _, i in pontos]
        media = sum((t2 - t1) * (i1 + i2) / 2 for (t1, i1), (t2, i2) in zip(pontos, pontos[1:])) / pontos[-1][0]
        print(f"Simulação de 4 ciclos: mínimo {min(correntes):.4f} A, máximo {max(correntes):.4f} A, média {media:.4f} A")
    elif args.modo == "decoupling":
        print(f"Déficit de {args.di:g} A durante {eng(args.dt, 's')}")
        for c in args.c:
            print(f"C = {eng(c, 'F'):>7}: queda de {eng(args.di * args.dt / c, 'V')}")
    elif args.modo == "adc":
        niveis = 2 ** args.bits
        print(f"{args.bits} bits, {niveis} códigos, faixa de 0 a {args.vref:g} V, degrau de {eng(args.vref / niveis, 'V')}")
        for v in args.v:
            codigo = adc(v, args.bits, args.vref)
            print(f"{v:6.3f} V -> código {codigo:4d}  (faixa de {codigo * args.vref / niveis:.4f} a {(codigo + 1) * args.vref / niveis:.4f} V)")
    elif args.modo == "alias":
        nyquist = args.fs / 2
        aparente = abs(args.f - args.fs * round(args.f / args.fs))
        print(f"Sampling {args.fs:g} Hz, limite de Nyquist {nyquist:g} Hz, tom de {args.f:g} Hz")
        print(f"Frequência aparente: {aparente:g} Hz" + ("  (sem aliasing)" if args.f <= nyquist else ""))
        print("n   tom original   tom aparente")
        for n in range(8):
            print(f"{n}   {round(math.cos(2 * math.pi * args.f * n / args.fs), 4) + 0.0:+.4f}        {round(math.cos(2 * math.pi * aparente * n / args.fs), 4) + 0.0:+.4f}")
    elif args.modo == "pdm":
        if not -1 <= args.nivel <= 1:
            parser.error("use um nível entre -1 e 1")
        bits = pdm([args.nivel] * args.bits)
        print(f"Nível {args.nivel:+g} em uma escala de -1 a 1")
        print("Fluxo PDM: " + "".join(map(str, bits)))
        print(f"Uns: {sum(bits)} de {len(bits)} ({100 * sum(bits) / len(bits):.1f}%)")
        print(f"Amostras PCM, blocos de {args.bloco} bits: " + " ".join(f"{v:+.3f}" for v in pcm(bits, args.bloco)))
        seno = [0.8 * math.sin(2 * math.pi * k / 256) for k in range(256)]
        amostras = pcm(pdm(seno), 32)
        print("Seno de amplitude 0,8, um ciclo em 256 bits, blocos de 32: " + " ".join(f"{v:+.2f}" for v in amostras))
    elif args.modo == "mac":
        if len(args.entradas) != len(args.pesos):
            parser.error("entradas e weights precisam ter o mesmo tamanho")
        acumulador = 0
        print(f"Início: acumulador = {acumulador}")
        for x, w in zip(args.entradas, args.pesos):
            acumulador += x * w
            print(f"+ ({w}) × ({x}) = {x * w:+d}  ->  acumulador = {acumulador}")
        print(f"Valor real representado, escala {args.escala:g}: {acumulador * args.escala:g}")
        print(f"Com bias {args.vies}: {acumulador + args.vies}. Depois de ReLU: {max(0, acumulador + args.vies)}")
    elif args.modo == "detector":
        janelas = [("A", [1200, 600, -600, -1200]), ("B", [0, 900, -300, 0])] if args.janela is None else [("dada", args.janela)]
        for nome, janela in janelas:
            media, pico, a, b = caracteristicas(janela)
            acumulador, alta = decidir(a, b)
            print(f"Janela {nome}: média {media:.3f}, pico {pico:.3f}, códigos ({a}, {b}), acumulador {' -> '.join(map(str, acumulador))}, saída {'alta' if alta else 'baixa'}")
    elif args.modo == "train":
        treino, teste = conjunto(args.semente, 200), conjunto(args.semente + 1000, 200)
        pesos, limiar = treinar(treino)
        print("200 janelas sintéticas para treino e 200 para teste, metade anormais. Códigos de 0 a 4.")
        print("Regra                      weights     limiar   acertos   alarmes falsos   falhas perdidas")
        for nome, w, lim in (("Escolhida à mão", (2, -1), 2), ("Aprendida no treino", pesos, limiar)):
            vp, fn, fp, vn = avaliar(teste, w, lim)
            print(f"{nome:<26} {str(w):<9} {lim:>6}   {vp + vn:>3}/200   {fp:>14}   {fn:>15}")
        colisoes = {}
        for a, b, r in teste:
            colisoes.setdefault((a, b), set()).add(r)
        mistos = sorted(k for k, v in colisoes.items() if len(v) == 2)
        print(f"Pares de códigos (a, b) que aparecem nas duas classes: {mistos}")
    else:
        print(f"Memória: {args.banda:g} GB/s. Aritmética: até {args.pico:g} bilhões de operações/s. Transição em {args.pico / args.banda:g} operações/byte.")
        for i in args.intensidade:
            memoria = args.banda * i
            print(f"{i:g} operações/byte: memória permite {memoria:g}, teto = {min(memoria, args.pico):g} bilhões de operações/s ({'memória' if memoria < args.pico else 'aritmética'} limita)")


if __name__ == "__main__":
    main()
