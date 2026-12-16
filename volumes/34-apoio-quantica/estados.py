"""Vetores de estado, portas e as distribuições dos experimentos do volume.

Convenção: o qubit A é o bit da esquerda do rótulo. Com dois qubits, os índices
0, 1, 2 e 3 do vetor correspondem aos rótulos 00, 01, 10 e 11.
"""

import cmath
import math

R2 = 1 / math.sqrt(2)
H = [[R2, R2], [R2, -R2]]
X = [[0, 1], [1, 0]]
Z = [[1, 0], [0, -1]]


def fase(graus):
    """Porta P(φ): multiplica a amplitude de |1⟩ por um número de módulo 1 e ângulo φ."""
    return [[1, 0], [0, cmath.exp(1j * math.radians(graus))]]


def giro(graus):
    """Rotação real: leva |0⟩ a cos(θ/2)|0⟩ + sen(θ/2)|1⟩."""
    c, s = math.cos(math.radians(graus) / 2), math.sin(math.radians(graus) / 2)
    return [[c, -s], [s, c]]


def zero(n):
    """O estado |00…0⟩ de n qubits."""
    return [1] + [0] * (2 ** n - 1)


def peso(qubit, n):
    """Peso binário do qubit no índice: com dois qubits, A vale 2 e B vale 1."""
    return 1 << (n - 1 - qubit)


def porta(estado, matriz, qubit, n):
    """Aplica uma porta de um qubit. Lê o par antigo antes de escrever o novo."""
    saida = list(estado)
    mascara = peso(qubit, n)
    for i in range(len(estado)):
        if i & mascara:
            continue
        j = i | mascara
        a, b = estado[i], estado[j]
        saida[i] = matriz[0][0] * a + matriz[0][1] * b
        saida[j] = matriz[1][0] * a + matriz[1][1] * b
    return saida


def cnot(estado, controle, alvo, n):
    """Inverte o alvo nos termos em que o controle vale 1."""
    saida = list(estado)
    mc, ma = peso(controle, n), peso(alvo, n)
    for i in range(len(estado)):
        if i & mc and not i & ma:
            saida[i], saida[i | ma] = estado[i | ma], estado[i]
    return saida


def produto(a, b):
    """Produto tensorial de dois vetores: (ac, ad, bc, bd) para dois qubits."""
    return [x * y for x in a for y in b]


def probabilidades(estado):
    """Regra de Born: o quadrado do módulo de cada amplitude."""
    p = [abs(a) ** 2 for a in estado]
    if abs(sum(p) - 1) > 1e-9:
        raise ValueError(f'as probabilidades somam {sum(p)}')
    return p


def rotulos(n):
    return [format(i, f'0{n}b') for i in range(2 ** n)]


def medir(estado, qubit, n):
    """Medição em Z de um qubit: devolve, para 0 e para 1, a chance e o estado que resta."""
    mascara = peso(qubit, n)
    ramos = []
    for valor in (0, 1):
        resto = [a if bool(i & mascara) == bool(valor) else 0 for i, a in enumerate(estado)]
        p = sum(abs(a) ** 2 for a in resto)
        ramos.append((valor, p, [a / math.sqrt(p) for a in resto] if p > 1e-12 else None))
    return ramos


def em_x(estado, n):
    """Mudança de base: um H em cada linha, logo antes da leitura em Z."""
    for q in range(n):
        estado = porta(estado, H, q, n)
    return estado


def bell():
    """(|00⟩ + |11⟩)/√2: H em A e CNOT de A para B."""
    return cnot(porta(zero(2), H, 0, 2), 0, 1, 2)


def marcar_endereco(estado, alvo):
    """Oráculo de fase: troca o sinal da amplitude do endereço alvo, com X, H, CNOT, H, X."""
    for q, bit in enumerate(alvo):
        if bit == '0':
            estado = porta(estado, X, q, 2)
    estado = porta(estado, H, 1, 2)
    estado = cnot(estado, 0, 1, 2)
    estado = porta(estado, H, 1, 2)
    for q, bit in enumerate(alvo):
        if bit == '0':
            estado = porta(estado, X, q, 2)
    return estado


def difusao(estado):
    """Reflete cada amplitude em torno da média, calculada uma vez, antes do loop."""
    m = sum(estado) / len(estado)
    return [2 * m - a for a in estado]


def grover(alvo):
    estado = em_x(zero(2), 2)
    return difusao(marcar_endereco(estado, alvo))


def segredo(s):
    """Bernstein–Vazirani com dois bits: uma consulta ao oráculo de fase devolve s."""
    estado = em_x(zero(2), 2)
    for q, bit in enumerate(s):
        if bit == '1':
            estado = porta(estado, Z, q, 2)
    return em_x(estado, 2)


def misturar(partes):
    """Média de distribuições, com weights: é como se combinam alternativas sorteadas."""
    total = [0.0] * len(partes[0][1])
    for w, p in partes:
        total = [t + w * x for t, x in zip(total, p)]
    return total


def distribuicao(caso, base='Z', graus=60.0, alvo='10'):
    """Devolve os rótulos e as probabilidades ideais de um experimento."""
    def ler(estado, n):
        return probabilidades(em_x(estado, n) if base == 'X' else estado)

    um = zero(1)
    if caso == 'h':
        return rotulos(1), ler(porta(um, H, 0, 1), 1)
    if caso == 'hh':
        return rotulos(1), ler(porta(porta(um, H, 0, 1), H, 0, 1), 1)
    if caso == 'hzh':
        e = porta(porta(porta(um, H, 0, 1), Z, 0, 1), H, 0, 1)
        return rotulos(1), ler(e, 1)
    if caso == 'phase':
        e = porta(porta(porta(um, H, 0, 1), fase(graus), 0, 1), H, 0, 1)
        return rotulos(1), ler(e, 1)
    if caso == 'mixture':
        return rotulos(1), misturar([(0.5, ler([1, 0], 1)), (0.5, ler([0, 1], 1))])
    if caso == 'h-measure-h':
        # dois bits do mesmo qubit: a leitura do meio e a leitura final
        p = [0.0] * 4
        for valor, chance, resto in medir(porta(um, H, 0, 1), 0, 1):
            final = ler(porta(resto, H, 0, 1), 1)
            p[2 * valor], p[2 * valor + 1] = chance * final[0], chance * final[1]
        return rotulos(2), p
    if caso == 'bell':
        return rotulos(2), ler(bell(), 2)
    if caso == 'classical-pair':
        return rotulos(2), misturar([(0.5, ler([1, 0, 0, 0], 2)), (0.5, ler([0, 0, 0, 1], 2))])
    if caso == 'grover':
        return rotulos(2), ler(grover(alvo), 2)
    if caso == 'secret':
        return rotulos(2), ler(segredo(alvo), 2)
    raise ValueError(f'experimento desconhecido: {caso}')


CASOS = ['h', 'hh', 'hzh', 'h-measure-h', 'phase', 'mixture', 'bell', 'classical-pair', 'grover',
         'secret']


def com_erro(p, erro):
    """Distribuição registrada quando cada bit lido é invertido com probabilidade erro."""
    n = len(p).bit_length() - 1
    saida = [0.0] * len(p)
    for i, pi in enumerate(p):
        for j in range(len(p)):
            trocados = bin(i ^ j).count('1')
            saida[j] += pi * erro ** trocados * (1 - erro) ** (n - trocados)
    return saida
