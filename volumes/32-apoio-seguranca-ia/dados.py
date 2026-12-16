"""Mensagens fictícias, rotuladas como lixo ou normal, e um classificador linear treinado nelas.

O conjunto é sorteado com semente fixa. O classificador é uma regressão logística sobre a
presença de cada palavra, treinada por descida do gradiente, como nos volumes 19 e 20.
"""

import math
import random

SEMENTE = 2026
DE_LIXO = ['promoção', 'ganhe', 'prêmio', 'clique', 'dinheiro', 'grátis', 'oferta', 'urgente',
           'sorteio', 'cartão', 'desconto', 'exclusivo']
NORMAIS = ['reunião', 'livro', 'feira', 'leitura', 'reserva', 'devolução', 'sexta', 'autor',
           'lista', 'horário', 'catálogo', 'banca']
NEUTRAS = ['olá', 'obrigado', 'hoje', 'amanhã', 'segue', 'anexo', 'sobre', 'para', 'com',
           'ainda', 'aviso', 'equipe', 'favor', 'confirmar', 'mensagem', 'nova']


def mensagem(sorteio, rotulo):
    """Sete a onze palavras: a maioria da classe, algumas neutras, uma ou outra da classe oposta."""
    proprias, alheias = (DE_LIXO, NORMAIS) if rotulo == 1 else (NORMAIS, DE_LIXO)
    palavras = []
    for _ in range(sorteio.randint(7, 11)):
        r = sorteio.random()
        fonte = proprias if r < 0.5 else NEUTRAS if r < 0.9 else alheias
        palavras.append(sorteio.choice(fonte))
    return palavras


def conjunto(n, semente):
    """n mensagens, metade de cada classe. Rótulo 1 é lixo."""
    sorteio = random.Random(semente)
    exemplos = [(mensagem(sorteio, i % 2), i % 2) for i in range(n)]
    sorteio.shuffle(exemplos)
    return exemplos


def treino_e_teste():
    return conjunto(600, SEMENTE), conjunto(300, SEMENTE + 1)


def sigmoide(z):
    return 1 / (1 + math.exp(-max(-30, min(30, z))))


def treinar(exemplos, epocas=30, taxa=0.5):
    """Devolve um weight por palavra e o bias. A ordem dos exemplos é fixa."""
    pesos, vies = {}, 0.0
    for _ in range(epocas):
        for palavras, rotulo in exemplos:
            presentes = set(palavras)
            p = sigmoide(vies + sum(pesos.get(w, 0.0) for w in presentes))
            erro = p - rotulo
            vies -= taxa * erro / 10
            for w in presentes:
                pesos[w] = pesos.get(w, 0.0) - taxa * erro / 10
    return pesos, vies


def nota(modelo, palavras):
    """Probabilidade de lixo que o modelo dá à mensagem."""
    pesos, vies = modelo
    return sigmoide(vies + sum(pesos.get(w, 0.0) for w in set(palavras)))


def acerto(modelo, exemplos):
    certos = sum((nota(modelo, palavras) >= 0.5) == (rotulo == 1) for palavras, rotulo in exemplos)
    return certos / len(exemplos)
