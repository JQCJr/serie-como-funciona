"""Aumento de dados: ensinar à rede, com cópias transformadas, o que a forma dela não ensina.

Uso: python3 aumento.py shift | noise | label  [--epochs 20] [--seed 7]
shift  treino só na metade esquerda, com e sem cópias deslocadas para a direita
noise  treino com e sem cópias com pontos trocados, teste com ruído
label  uma transformação que muda a classe, usada como se não mudasse
"""

import argparse
import random

from imagens import LADO, conjunto
from rede_conv import Convolucional, Densa, acerto, treinar


def deslocar(img, dc):
    """A mesma imagem com tudo dc colunas para a direita. As colunas que entram vêm apagadas."""
    return [[0.0] * dc + linha[:LADO - dc] for linha in img]


def folga(img):
    """Quantas colunas a figura ainda pode andar para a direita sem sair da grade."""
    usadas = [j for linha in img for j, v in enumerate(linha) if v > 0.5]
    return LADO - 1 - max(usadas)


def com_deslocamentos(pares, copias, sorteio):
    """Cada imagem, mais `copias` cópias deslocadas por um sorteio entre as distâncias que cabem."""
    saida = []
    for img, classe in pares:
        saida.append((img, classe))
        for _ in range(copias):
            saida.append((deslocar(img, sorteio.randint(1, folga(img))), classe))
    return saida


def com_ruido(pares, chance, sorteio):
    """Cada imagem, mais uma cópia em que cada ponto troca de estado com a chance dada."""
    saida = []
    for img, classe in pares:
        saida.append((img, classe))
        saida.append(([[1.0 - v if sorteio.random() < chance else v for v in linha] for linha in img], classe))
    return saida


def transpor(img):
    """Linhas viram colunas: o traço vertical vira horizontal, e o horizontal, vertical."""
    return [list(coluna) for coluna in zip(*img)]


def redes(semente):
    sorteio = random.Random(semente)
    return sorteio, {'convolucional': Convolucional(sorteio), 'densa': Densa(sorteio)}


def modo_shift(opt):
    base = conjunto(300, 1, colunas=range(0, 4))
    mais = conjunto(1500, 4, colunas=range(0, 4))
    teste_igual = conjunto(200, 2, colunas=range(0, 4))
    teste_outro = conjunto(200, 3, colunas=range(4, 8))
    print('treino sempre com o traço nas colunas 0 a 3 |', opt.epocas, 'epochs')
    print('rede | treino | imagens | acerto, colunas 0 a 3 | acerto, colunas 4 a 7')
    for nome in ('convolucional', 'densa'):
        for rotulo, montar in (('só as originais', lambda s: base),
                               ('mais originais', lambda s: mais),
                               ('com 4 cópias deslocadas', lambda s: com_deslocamentos(base, 4, s))):
            sorteio, r = redes(opt.semente)
            treino = montar(sorteio)
            treinar(r[nome], treino, opt.epocas, sorteio)
            print(f'{nome} | {rotulo} | {len(treino)} | {acerto(r[nome], teste_igual):.1%}'
                  f' | {acerto(r[nome], teste_outro):.1%}')
    exemplo = base[0][0]
    print('uma imagem do treino e duas cópias deslocadas:')
    for linha in zip(exemplo, deslocar(exemplo, 2), deslocar(exemplo, folga(exemplo))):
        print('   ' + '   '.join(' '.join('#' if v > 0.5 else '.' for v in parte) for parte in linha))


def modo_noise(opt):
    base = conjunto(300, 1)
    testes = [(f'{c:.0%}', conjunto(200, 2, ruido=c)) for c in (0.0, 0.05, 0.10)]
    print('treino: 300 imagens, traço em qualquer posição |', opt.epocas, 'epochs')
    print('rede | treino | imagens | ' + ' | '.join(f'acerto, ruído {n}' for n, _ in testes))
    for nome in ('convolucional', 'densa'):
        for rotulo, montar in (('só limpas', lambda s: base),
                               ('com cópias com ruído de 5%', lambda s: com_ruido(base, 0.05, s))):
            sorteio, r = redes(opt.semente)
            treino = montar(sorteio)
            treinar(r[nome], treino, opt.epocas, sorteio)
            print(f'{nome} | {rotulo} | {len(treino)} | '
                  + ' | '.join(f'{acerto(r[nome], t):.1%}' for _, t in testes))


def modo_label(opt):
    base = conjunto(300, 1)
    teste = conjunto(200, 2)
    print('treino: 300 imagens, mais 300 cópias transpostas com a classe da original |', opt.epocas, 'epochs')
    print('rede | treino | acerto no teste | acerto por classe: vertical, horizontal, diagonal')
    for nome in ('convolucional', 'densa'):
        for rotulo, montar in (('só as originais', lambda: base),
                               ('com as cópias transpostas', lambda: base + [(transpor(i), c) for i, c in base])):
            sorteio, r = redes(opt.semente)
            treino = montar()
            treinar(r[nome], treino, opt.epocas, sorteio)
            por = [acerto(r[nome], [(i, c) for i, c in teste if c == k]) for k in range(3)]
            print(f'{nome} | {rotulo} | {acerto(r[nome], teste):.1%} | '
                  + ', '.join(f'{v:.1%}' for v in por))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('shift', 'noise', 'label'))
    cli.add_argument('--epochs', dest='epocas', type=int, default=20)
    cli.add_argument('--seed', dest='semente', type=int, default=7)
    opt = cli.parse_args()
    {'shift': modo_shift, 'noise': modo_noise, 'label': modo_label}[opt.modo](opt)


if __name__ == '__main__':
    main()
