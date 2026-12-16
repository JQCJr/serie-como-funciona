"""As imagens do volume: grades de 8 × 8 com um traço de três pontos.

Três classes: traço vertical, horizontal e diagonal. A posição do traço varia.
Uma imagem é uma lista de 8 linhas, cada linha com 8 números: 1.0 é ponto aceso, 0.0 é apagado.

Copiado do laboratório do volume 22, sem mudanças.
"""

import random

LADO = 8
CLASSES = ('vertical', 'horizontal', 'diagonal')
PASSOS = {'vertical': (1, 0), 'horizontal': (0, 1), 'diagonal': (1, 1)}


def figura(classe, linha, coluna):
    """Um traço de três pontos que começa em (linha, coluna)."""
    img = [[0.0] * LADO for _ in range(LADO)]
    dl, dc = PASSOS[classe]
    for k in range(3):
        img[linha + k * dl][coluna + k * dc] = 1.0
    return img


def posicoes(classe, colunas=None):
    """Todas as posições de início em que o traço cabe na grade."""
    dl, dc = PASSOS[classe]
    todas = [(i, j) for i in range(LADO - 2 * dl) for j in range(LADO - 2 * dc)]
    if colunas is None:
        return todas
    return [(i, j) for i, j in todas if j in colunas and j + 2 * dc in colunas]


def conjunto(n, semente, colunas=None, ruido=0.0):
    """n pares (imagem, número da classe), sorteados. ruido é a chance de inverter cada ponto."""
    sorteio, pares = random.Random(semente), []
    for _ in range(n):
        c = sorteio.randrange(len(CLASSES))
        i, j = sorteio.choice(posicoes(CLASSES[c], colunas))
        img = figura(CLASSES[c], i, j)
        if ruido:
            img = [[1.0 - v if sorteio.random() < ruido else v for v in linha] for linha in img]
        pares.append((img, c))
    return pares


def desenhar(img, aceso='#', apagado='.'):
    for linha in img:
        print(' '.join(aceso if v > 0.5 else apagado for v in linha))


def lado_a_lado(imagens, titulos, formato=None):
    """Imprime várias grades na mesma faixa, com um título sobre cada uma."""
    formato = formato or (lambda v: '#' if v > 0.5 else '.')
    textos = [[' '.join(formato(v) for v in linha) for linha in img] for img in imagens]
    larguras = [max(len(t), max(len(x) for x in tx)) for t, tx in zip(titulos, textos)]
    print('   '.join(t.ljust(w) for t, w in zip(titulos, larguras)))
    for k in range(max(len(tx) for tx in textos)):
        print('   '.join((tx[k] if k < len(tx) else '').ljust(w) for tx, w in zip(textos, larguras)))
