#!/usr/bin/env python3
"""Laboratório do volume 10 da série Como funciona: Do silício ao rack.

Contas do guia, uma por comando. Usa só a biblioteca padrão do Python 3.

    python3 lab_silicio.py --help
    python3 lab_silicio.py wafer
    python3 lab_silicio.py lot --starts 85
"""
import argparse
import math


def br(x, d=2):
    """Número com vírgula decimal e ponto de milhar."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def wafer(a):
    r = a.diametro / 2
    teto = math.pi * r * r / (a.largura * a.altura)
    print(f"Wafer de {br(a.diametro, 0)} mm, die de {br(a.largura, 1)} × {br(a.altura, 1)} mm ({br(a.largura * a.altura, 0)} mm²)")
    print(f"Teto por área: {br(teto, 1)} dies")
    ru = r - a.borda
    px, py = a.largura + a.rua, a.altura + a.rua
    melhor = 0
    for ox in (0.0, px / 2):
        for oy in (0.0, py / 2):
            n = 0
            i0 = int(-r // px) - 2
            j0 = int(-r // py) - 2
            for i in range(i0, -i0 + 1):
                for j in range(j0, -j0 + 1):
                    x0, y0 = ox + i * px, oy + j * py
                    cantos = [(x0, y0), (x0 + a.largura, y0), (x0, y0 + a.altura), (x0 + a.largura, y0 + a.altura)]
                    if all(x * x + y * y <= ru * ru for x, y in cantos):
                        n += 1
            melhor = max(melhor, n)
    print(f"Retângulos inteiros, com rua de {br(a.rua, 2)} mm e exclusão de borda de {br(a.borda, 0)} mm: {melhor}")
    print(f"Perda em relação ao teto: {br(100 * (1 - melhor / teto), 0)}%")
    return melhor


def rendimento(a):
    print(f"Modelo de Poisson, D = {br(a.defeitos, 2)} defeito/cm²")
    for area in a.areas:
        y = math.exp(-a.defeitos * area)
        print(f"  área {br(area, 1)} cm²: Y = exp(−{br(a.defeitos * area, 2)}) = {br(100 * y, 1)}%")
    if len(a.areas) == 2:
        g, p = max(a.areas), min(a.areas)
        k = round(g / p)
        yp = math.exp(-a.defeitos * p)
        print(f"  {k} dies de {br(p, 1)} cm² bons ao acaso: {br(100 * yp ** k, 1)}%; com dies testados antes da montagem, cada um tem {br(100 * yp, 1)}%")


def fio(a):
    rc = a.resistencia * a.capacitancia * 1e-15
    print(f"RC = {br(a.resistencia, 0)} Ω × {br(a.capacitancia, 0)} fF = {br(rc * 1e12, 1)} ps")
    q = a.corrente * a.trecho * 1e-3
    print(f"Queda = {br(a.corrente, 1)} A × {br(a.trecho, 1)} mΩ = {br(q * 1e3, 1)} mV, ou {br(100 * q / a.tensao, 1)}% de {br(a.tensao, 2)} V")
    print(f"Energia em {br(a.capacitancia, 0)} fF a {br(a.tensao, 2)} V: {br(a.capacitancia * a.tensao ** 2 / 2, 1)} fJ; com o dobro da capacitância, {br(a.capacitancia * a.tensao ** 2, 1)} fJ")


def filme(a):
    print(f"Deposição por layer atômica: {a.ciclos} ciclos × {br(a.passo, 2)} nm = {br(a.ciclos * a.passo, 1)} nm")
    print(f"Abertura numérica de {br(a.na1, 2)} para {br(a.na2, 2)}: dimensão mínima × {br(a.na1 / a.na2, 2)}")


def termica(a):
    print(f"ΔT = {br(a.potencia, 0)} W × {br(a.rth, 2)} °C/W = {br(a.potencia * a.rth, 1)} °C entre junction e fluido")


def barramento(a):
    for i in (a.corrente, 2 * a.corrente):
        print(f"{br(i, 0)} A em {br(a.resistencia, 2)} mΩ: queda de {br(i * a.resistencia * 1e-3, 2)} V, dissipação de {br(i * i * a.resistencia * 1e-3, 0)} W")
    print(f"Mesma potência em outra tensão: {br(a.potencia, 0)} W ÷ {br(a.nucleo, 2)} V = {br(a.potencia / a.nucleo, 0)} A; ÷ {br(a.rack, 0)} V = {br(a.potencia / a.rack, 1)} A")


def conversor(a):
    ent = a.saida / a.eficiencia
    print(f"Saída de {br(a.saida, 0)} kW com eficiência de {br(100 * a.eficiencia, 0)}%: entrada de {br(ent, 2)} kW, perda de {br(ent - a.saida, 2)} kW")


def vazao(a):
    m = a.calor / (4.18 * a.delta)
    print(f"Água retirando {br(a.calor, 0)} kW com aquecimento de {br(a.delta, 0)} °C: {br(m, 2)} kg/s, cerca de {br(m * 60, 0)} L/min")
    m2 = a.calor / (4.18 * a.delta / 2)
    print(f"Com metade do aquecimento ({br(a.delta / 2, 0)} °C): {br(m2, 2)} kg/s, cerca de {br(m2 * 60, 0)} L/min")


def fontes(a):
    resta = (a.modulos - 1) * a.cada
    print(f"{a.modulos} módulos de {br(a.cada, 0)} kW; com um indisponível, restam {br(resta, 0)} kW")
    for c in a.cargas:
        print(f"  carga de {br(c, 0)} kW: {'cabe' if c <= resta else 'excede a capacidade restante'}")


def rede(a):
    desce, sobe = a.portas * a.taxa, a.subidas * a.taxa
    print(f"{a.portas} portas de {br(a.taxa, 0)} Gb/s para os nós: {br(desce / 1000, 1)} Tb/s")
    print(f"{a.subidas} subidas de {br(a.taxa, 0)} Gb/s: {br(sobe / 1000, 1)} Tb/s")
    print(f"Razão de sobreassinatura: {br(desce / sobe, 0)}:1")
    print(f"Uma porta de {br(a.taxa, 0)} Gb/s transporta até {br(a.taxa / 8, 0)} GB/s")


def inventario(a):
    g = a.bandejas * a.gpus
    print(f"{a.bandejas} bandejas × {a.gpus} GPUs = {g} GPUs; {a.bandejas} × {a.cpus} CPUs = {a.bandejas * a.cpus} CPUs")
    print(f"Memória das GPUs: {g} × {br(a.memoria, 0)} GB = {br(g * a.memoria, 0)} GB = {br(g * a.memoria / 1000, 3)} TB")


def binom_cauda(n, p, k):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def lote(a):
    print(f"Meta: pelo menos {a.meta} aprovações, com {br(100 * a.aprovacao, 0)}% de chance por montagem")
    print(f"Pelo valor esperado: {a.meta}/{br(a.aprovacao, 2)} = {br(a.meta / a.aprovacao, 1)} montagens")
    for n in a.montagens:
        print(f"  {n} montagens: chance de {br(100 * binom_cauda(n, a.aprovacao, a.meta), 2)}%")
    n = a.meta
    while binom_cauda(n, a.aprovacao, a.meta) < a.confianca:
        n += 1
    print(f"Menor número de montagens com chance de pelo menos {br(100 * a.confianca, 0)}%: {n}")


def energia(a):
    for nome, kw, mi in (("A", a.a[0], a.a[1]), ("B", a.b[0], a.b[1])):
        print(f"Trabalho {nome}: {br(kw, 0)} kW por {br(mi, 0)} min = {br(kw * mi / 60, 1)} kWh")
    print(f"Por exemplo processado: {br(a.rack, 0)} kW × {br(a.segundos, 0)} s = {br(a.rack * a.segundos / 1000, 1)} MJ; ÷ {a.exemplos} = {br(a.rack * a.segundos / a.exemplos, 1)} kJ")


def passo(a):
    t = [1000 * a.ler / a.banda, 1000 * a.operacoes / a.pico, 1000 * a.enviar / a.enlace]
    for nome, v in zip(("Ler memória", "Calcular", "Enviar"), t):
        print(f"{nome}: {br(v, 0)} ms")
    print(f"Tudo em série: {br(sum(t), 0)} ms")
    print(f"Leitura e cálculo sobrepostos, envio ao final: {br(max(t[0], t[1]) + t[2], 0)} ms")
    print(f"Com o dobro do pico aritmético, mesma sobreposição: {br(max(t[0], t[1] / 2) + t[2], 0)} ms")


def main():
    p = argparse.ArgumentParser(description="Contas do guia Do silício ao rack.")
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("wafer", help="quantos dies cabem em um wafer")
    q.add_argument("--diameter", dest="diametro", type=float, default=300); q.add_argument("--width", dest="largura", type=float, default=30)
    q.add_argument("--height", dest="altura", type=float, default=20); q.add_argument("--street", dest="rua", type=float, default=0.1)
    q.add_argument("--edge", dest="borda", type=float, default=3); q.set_defaults(f=wafer)
    q = s.add_parser("yield", help="modelo de Poisson para o rendimento")
    q.add_argument("--defects", dest="defeitos", type=float, default=0.1); q.add_argument("--areas", type=float, nargs="+", default=[4, 2]); q.set_defaults(f=rendimento)
    q = s.add_parser("wire", help="atraso RC, queda resistiva e energia de um fio")
    q.add_argument("--resistance", dest="resistencia", type=float, default=200); q.add_argument("--capacitance", dest="capacitancia", type=float, default=50)
    q.add_argument("--current", dest="corrente", type=float, default=3); q.add_argument("--segment", dest="trecho", type=float, default=8)
    q.add_argument("--voltage", dest="tensao", type=float, default=0.8); q.set_defaults(f=fio)
    q = s.add_parser("film", help="espessura por ciclos e efeito da abertura numérica")
    q.add_argument("--cycles", dest="ciclos", type=int, default=50); q.add_argument("--per-cycle", dest="passo", type=float, default=0.1)
    q.add_argument("--na1", type=float, default=0.33); q.add_argument("--na2", type=float, default=0.55); q.set_defaults(f=filme)
    q = s.add_parser("thermal", help="diferença de temperatura em um caminho térmico")
    q.add_argument("--power", dest="potencia", type=float, default=500); q.add_argument("--rth", type=float, default=0.08); q.set_defaults(f=termica)
    q = s.add_parser("busbar", help="queda e dissipação em um barramento")
    q.add_argument("--current", dest="corrente", type=float, default=200); q.add_argument("--resistance", dest="resistencia", type=float, default=0.5)
    q.add_argument("--power", dest="potencia", type=float, default=1000); q.add_argument("--core", dest="nucleo", type=float, default=0.8)
    q.add_argument("--rack", type=float, default=54); q.set_defaults(f=barramento)
    q = s.add_parser("converter", help="entrada e perda de um estágio de conversão")
    q.add_argument("--output", dest="saida", type=float, default=90); q.add_argument("--efficiency", dest="eficiencia", type=float, default=0.95); q.set_defaults(f=conversor)
    q = s.add_parser("flow", help="vazão de água para retirar um calor")
    q.add_argument("--heat", dest="calor", type=float, default=100); q.add_argument("--delta", type=float, default=10); q.set_defaults(f=vazao)
    q = s.add_parser("supplies", help="capacidade com um módulo indisponível")
    q.add_argument("--modules", dest="modulos", type=int, default=5); q.add_argument("--each", dest="cada", type=float, default=20)
    q.add_argument("--loads", dest="cargas", type=float, nargs="+", default=[75, 85]); q.set_defaults(f=fontes)
    q = s.add_parser("network", help="razão de sobreassinatura de um comutador")
    q.add_argument("--ports", dest="portas", type=int, default=8); q.add_argument("--uplinks", dest="subidas", type=int, default=4)
    q.add_argument("--rate", dest="taxa", type=float, default=400); q.set_defaults(f=rede)
    q = s.add_parser("inventory", help="GPUs, CPUs e memória de um rack")
    q.add_argument("--trays", dest="bandejas", type=int, default=18); q.add_argument("--gpus", type=int, default=4)
    q.add_argument("--cpus", type=int, default=2); q.add_argument("--memory", dest="memoria", type=float, default=288); q.set_defaults(f=inventario)
    q = s.add_parser("lot", help="chance de entregar um lot")
    q.add_argument("--target", dest="meta", type=int, default=72); q.add_argument("--pass-rate", dest="aprovacao", type=float, default=0.9)
    q.add_argument("--starts", dest="montagens", type=int, nargs="+", default=[80, 84, 85]); q.add_argument("--confidence", dest="confianca", type=float, default=0.95); q.set_defaults(f=lote)
    q = s.add_parser("energy", help="energia de dois trabalhos e por exemplo")
    q.add_argument("--a", type=float, nargs=2, default=[100, 12]); q.add_argument("--b", type=float, nargs=2, default=[120, 9])
    q.add_argument("--rack", type=float, default=60); q.add_argument("--seconds", dest="segundos", type=float, default=30)
    q.add_argument("--examples", dest="exemplos", type=int, default=900); q.set_defaults(f=energia)
    q = s.add_parser("step", help="tempo de um passo distribuído")
    q.add_argument("--read", dest="ler", type=float, default=80); q.add_argument("--bandwidth", dest="banda", type=float, default=2000)
    q.add_argument("--operations", dest="operacoes", type=float, default=12); q.add_argument("--peak", dest="pico", type=float, default=300)
    q.add_argument("--send", dest="enviar", type=float, default=4); q.add_argument("--link", dest="enlace", type=float, default=100); q.set_defaults(f=passo)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
