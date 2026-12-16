"""A feira que este laboratório governa: encomendas, modelo e a regra do sinal.

Doze semanas de encomendas fictícias. A livraria cobra sinal de 20% do preço
quando o modelo estima atraso na retirada; com o sinal pago, o cliente atrasa
menos. Uma parte das encomendas, sorteada, nunca paga sinal: o grupo de controle.
Na semana 8, as encomendas do site passam a sair de outro depósito e atrasam mais,
como no mês seguinte do volume 37.
"""

import math
import random
from contextlib import contextmanager

SEMANAS = 12
POR_SEMANA = 100
LIMIAR = 0.5              # a partir desta probabilidade, a regra cobra sinal
CONTROLE = 0.10           # parte das encomendas que nunca paga sinal
CONTROLE_RISCO = 0.10     # a mesma parte, entre as de pontuação acima do limiar
EFEITO_SINAL = 0.6        # com sinal pago, a chance de atraso vezes 0,6
VIRADA = 8                # semana em que o site muda de depósito
DERIVA = 1.6              # quanto a mudança soma ao z das encomendas atingidas
DERIVA_EM = 'site'        # quem a mudança atinge: 'site', ou 'risco', as de sinal
GENEROS = ('Infantil', 'Poesia', 'Romance', 'Técnico')
VERSAO = 'atraso-v3'
# os weights do modelo, ajustados antes da semana 1: constante, páginas por 100,
# site, Técnico
PESOS = (-3.2, 0.55, -1.1, 1.4)


def chance(e, semana):
    """A chance verdadeira de atraso sem sinal. O modelo não conhece a semana."""
    z = -3.2 + 0.55 * e['paginas'] / 100 - 1.1 * e['site'] + 1.4 * e['tecnico']
    if semana >= VIRADA and atingida(e):
        z += DERIVA
    return 1 / (1 + math.exp(-z))


def atingida(e):
    """Se a mudança da semana VIRADA atinge esta encomenda."""
    if DERIVA_EM == 'risco':
        return pontuar(e) >= LIMIAR
    return bool(e['site'])


def pontuar(e):
    """A probabilidade de atraso que o modelo dá."""
    c, p, s, t = PESOS
    z = c + p * e['paginas'] / 100 + s * e['site'] + t * e['tecnico']
    return 1 / (1 + math.exp(-z))


def semana(n):
    """As encomendas da semana n, com o resultado já sorteado: sempre as mesmas."""
    r = random.Random(f'semana {n}')
    lista = []
    for k in range(1, POR_SEMANA + 1):
        e = {
            'id': f'S{n:02d}E{k:03d}',
            'semana': n,
            'site': int(r.random() < 0.5),
            'paginas': r.randrange(60, 620, 10),
            'tecnico': int(r.choice(GENEROS) == 'Técnico'),
            'preco': r.randrange(3000, 12001, 100),
        }
        e['pontuacao'] = round(pontuar(e), 3)
        parte = CONTROLE_RISCO if e['pontuacao'] >= LIMIAR else CONTROLE
        e['controle'] = r.random() < parte
        e['sinal'] = e['pontuacao'] >= LIMIAR and not e['controle']
        sorteio = r.random()               # o mesmo número decide com ou sem sinal
        p = chance(e, n)
        e['atrasaria'] = sorteio < p       # sem sinal
        e['atrasou'] = sorteio < p * (EFEITO_SINAL if e['sinal'] else 1)
        lista.append(e)
    return lista


def todas():
    return [e for n in range(1, SEMANAS + 1) for e in semana(n)]


def canal(e):
    return 'site' if e['site'] else 'balcão'


def wilson(k, n, z=1.96):
    """O intervalo de 95% para uma proporção, como no volume 35."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centro - meia, centro + meia


@contextmanager
def trocar(modulo, **valores):
    """Troca valores de um módulo durante o bloco e devolve os originais."""
    antigos = {k: getattr(modulo, k) for k in valores}
    for k, v in valores.items():
        setattr(modulo, k, v)
    try:
        yield
    finally:
        for k, v in antigos.items():
            setattr(modulo, k, v)
