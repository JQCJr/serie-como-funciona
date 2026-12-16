"""Confere as identidades usadas no volume. O ponto final é a mensagem OK.

Uso: python3 conferir.py
"""

import math

import chsh
import shor
import teleporte
from estados import (H, X, Z, bell, cnot, com_erro, distribuicao, em_x, grover, marcar_endereco,
                     porta, probabilidades, produto, segredo, zero)


def perto(a, b, folga=1e-9):
    return all(abs(x - y) < folga for x, y in zip(a, b)) and len(a) == len(b)


TESTES = []


def teste(nome):
    def registrar(funcao):
        TESTES.append((nome, funcao))
        return funcao
    return registrar


@teste('dois H restauram qualquer entrada')
def _():
    for entrada in ([1, 0], [0, 1], [0.6, 0.8], [0.6, -0.8j]):
        assert perto(porta(porta(entrada, H, 0, 1), H, 0, 1), entrada)


@teste('H, Z, H leva |0⟩ a |1⟩')
def _():
    assert perto(distribuicao('hzh')[1], [0, 1])


@teste('a fase de 60° dá P(0) = 3/4, e a de 120° dá 1/4')
def _():
    assert perto(distribuicao('phase', graus=60)[1], [0.75, 0.25])
    assert perto(distribuicao('phase', graus=120)[1], [0.25, 0.75])


@teste('medir entre os dois H dá quatro pares com 1/4')
def _():
    assert perto(distribuicao('h-measure-h')[1], [0.25] * 4)


@teste('|+⟩ e a mistura coincidem em Z e diferem em X')
def _():
    assert perto(distribuicao('h')[1], distribuicao('mixture')[1])
    assert perto(distribuicao('h', base='X')[1], [1, 0])
    assert perto(distribuicao('mixture', base='X')[1], [0.5, 0.5])


@teste('a ordem dos bits: X em A leva 01 a 11, e X em B leva 01 a 00')
def _():
    assert perto(porta([0, 1, 0, 0], X, 0, 2), [0, 0, 0, 1])
    assert perto(porta([0, 1, 0, 0], X, 1, 2), [1, 0, 0, 0])


@teste('a CNOT mantém 00 e 01 e troca 10 com 11')
def _():
    for entrada, saida in ((0, 0), (1, 1), (2, 3), (3, 2)):
        e = [0] * 4
        e[entrada] = 1
        assert cnot(e, 0, 1, 2).index(1) == saida


@teste('o produto de |+⟩ e |0⟩ é (1, 0, 1, 0)/√2')
def _():
    r = 1 / math.sqrt(2)
    assert perto(produto([r, r], [1, 0]), [r, 0, r, 0])


@teste('o par de Bell dá 00 e 11 em Z e em X; a mistura dá os quatro pares em X')
def _():
    assert perto(distribuicao('bell')[1], [0.5, 0, 0, 0.5])
    assert perto(distribuicao('bell', base='X')[1], [0.5, 0, 0, 0.5])
    assert perto(distribuicao('classical-pair', base='X')[1], [0.25] * 4)


@teste('o oráculo só troca o sinal do endereço marcado')
def _():
    uniforme = em_x(zero(2), 2)
    for k, alvo in enumerate(('00', '01', '10', '11')):
        esperado = [-0.5 if i == k else 0.5 for i in range(4)]
        assert perto(marcar_endereco(uniforme, alvo), esperado)


@teste('Grover acerta os quatro endereços com probabilidade 1')
def _():
    for k, alvo in enumerate(('00', '01', '10', '11')):
        assert perto(probabilidades(grover(alvo)), [float(i == k) for i in range(4)])


@teste('uma consulta devolve o segredo de dois bits')
def _():
    for k, s in enumerate(('00', '01', '10', '11')):
        assert perto(probabilidades(segredo(s)), [float(i == k) for i in range(4)])


@teste('erro de leitura: 0,75 vira 0,70 com erro de 10%, e a fonte equilibrada não muda')
def _():
    assert perto(com_erro([0.25, 0.75], 0.1), [0.30, 0.70])
    assert perto(com_erro([0.5, 0.5], 0.1), [0.5, 0.5])
    assert perto(com_erro([1, 0], 1), [0, 1])


@teste('CHSH: o par de Bell chega a 2√2, e a mistura fica abaixo de 2')
def _():
    def soma(nome):
        return sum(sinal * chsh.correlacao(chsh.fonte(nome, chsh.ALICE[a], chsh.BRUNO[b]))
                   for (a, b), sinal in chsh.SINAIS.items())
    assert abs(soma('bell') - 2 * math.sqrt(2)) < 1e-9
    assert soma('classica') < 2


@teste('teletransporte: B corrigido coincide com o estado enviado, em qualquer ângulo')
def _():
    from estados import medir
    for graus in (0, 37, 60, 90, 180, 250):
        for q, _, resto in medir(teleporte.preparar(graus), 0, 3):
            for a, _, final in medir(resto, 1, 3):
                final = porta(final, X, 2, 3) if a else final
                final = porta(final, Z, 2, 3) if q else final
                assert abs(teleporte.fidelidade(final, q, a, graus) - 1) < 1e-9


@teste('Shor com N = 15: a base 2 dá leituras 0, 4, 8 e 12, e a base 14 dá 0 e 8')
def _():
    p = shor.leituras(shor.transformar(shor.preparar(2)))
    assert perto(p, [0.25 if y % 4 == 0 else 0 for y in range(16)])
    p = shor.leituras(shor.transformar(shor.preparar(14)))
    assert perto(p, [0.5 if y % 8 == 0 else 0 for y in range(16)])
    assert shor.interpretar(4, 2) == (4, 'fatores 3 e 5')


def main():
    for nome, funcao in TESTES:
        funcao()
        print('passou |', nome)
    print(f'OK | {len(TESTES)} conferências')


if __name__ == '__main__':
    main()
