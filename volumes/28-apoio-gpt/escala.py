"""Quanto custa treinar: operações, tokens, memória, GPUs e energia, por conta. Não usa o torch.

Uso: python3 escala.py flops      (as operações do pré-treino deste volume)
     python3 escala.py chinchilla (modelos maiores, com 20 tokens por weight)
     python3 escala.py memory     (a memória do treino, por weight, e quantas GPUs ela pede)
     python3 escala.py parallel   (o gradiente dividido entre GPUs e o que elas trocam a cada passo)
     python3 escala.py split      (troca contra cálculo, e três modos de dividir um modelo grande)
As hipóteses de hardware estão no começo do arquivo; troque-as pelas da sua máquina.
"""

import argparse

# o modelo e o treino deste volume: gpt.py describe e treinar.py
WEIGHTS = 188_992
EMBEDDINGS = 32_768 + 6_144          # tokens e posições: a conta usual não os inclui
PASSOS, BATCH, CONTEXTO = 1500, 16, 96

# hipóteses, não medidas: uma GPU de data center que entrega 400 trilhões de operações por
# segundo no treino, já descontado o tempo perdido; 80 GB de memória; 0,7 kW, mais 20% do
# prédio (refrigeração e conversão de energia)
FLOPS_EFETIVOS = 400e12
MEMORIA_GPU = 80e9
KW_GPU, PREDIO = 0.7, 1.2
# hipóteses de rede, por GPU e em cada sentido: dentro do servidor, 450 GB/s;
# entre servidores, uma porta de 400 Gb/s, 50 GB/s
BANDA_DENTRO, BANDA_ENTRE = 450e9, 50e9


def operacoes(n, tokens):
    """Cerca de 6 operações por weight e por token: 2 na ida, 4 na volta."""
    return 6 * n * tokens


def bonito(x):
    nomes = ((1e24, 'setilhões'), (1e21, 'sextilhões'), (1e18, 'quintilhões'), (1e15, 'quatrilhões'),
             (1e12, 'trilhões'), (1e9, 'bilhões'), (1e6, 'milhões'))
    for lim, nome in nomes:
        if x >= lim:
            return f'{x / lim:.1f} {nome}'
    return f'{x:.0f}'


def flops():
    tokens = PASSOS * BATCH * CONTEXTO
    n = WEIGHTS - EMBEDDINGS
    c = operacoes(n, tokens)
    print(f'weights sem os embeddings | {n}')
    print(f'tokens vistos no treino | {PASSOS} passos x {BATCH} x {CONTEXTO} = {tokens}')
    print(f'operações | 6 x weights x tokens = {c:.2e}, {bonito(c)}')
    print(f'na GPU da hipótese | {c / FLOPS_EFETIVOS * 1000:.1f} ms')


def chinchilla():
    print('weights | tokens (20 por weight) | operações | GPU-dias | energia, MWh')
    for n in (125e6, 1.3e9, 7e9, 70e9, 400e9):
        d = 20 * n
        c = operacoes(n, d)
        horas = c / FLOPS_EFETIVOS / 3600
        mwh = horas * KW_GPU * PREDIO / 1000
        print(f'{bonito(n):>14s} | {bonito(d):>15s} | {c:.1e} | {horas / 24:10.1f} | {mwh:10.2f}')
    print(f'hipóteses | {FLOPS_EFETIVOS / 1e12:.0f} trilhões de operações por segundo por GPU,')
    print(f'            {KW_GPU} kW por GPU, prédio x {PREDIO}')


def memory():
    print('weights | memória do treino, 16 bytes por weight | GPUs de 80 GB só para isso')
    for n in (WEIGHTS, 1.5e9, 7e9, 70e9):
        m = 16 * n
        print(f'{bonito(n):>14s} | {m / 1e9:12.1f} GB | {max(1, -(-m // MEMORIA_GPU)):.0f}')
    print('16 bytes: weights e gradientes em 16 bits (2 + 2), e o Adam guarda uma cópia')
    print('em 32 bits e dois momentos (4 + 4 + 4); as ativações vêm por cima')


def parallel():
    # uma regressão linear de duas entradas; o gradiente do erro quadrático médio
    dados = [((x, x * x % 7), 3 * x + 1) for x in range(1, 17)]
    w = (0.5, -0.2)

    def grad(lote):
        g = [0.0, 0.0]
        for (a, b), y in lote:
            e = w[0] * a + w[1] * b - y
            g[0] += 2 * e * a / len(lote)
            g[1] += 2 * e * b / len(lote)
        return g

    inteiro = grad(dados)
    partes = [grad(dados[k::4]) for k in range(4)]
    media = [sum(p[j] for p in partes) / 4 for j in range(2)]
    print('o gradiente de 16 exemplos | ' + ' '.join(f'{v:+.4f}' for v in inteiro))
    for k, p in enumerate(partes, 1):
        print(f'GPU {k}, 4 exemplos | ' + ' '.join(f'{v:+.4f}' for v in p))
    print('média das 4 GPUs | ' + ' '.join(f'{v:+.4f}' for v in media))
    print('o que cada GPU envia por passo, no all-reduce em anel, com gradientes de 2 bytes:')
    for n in (WEIGHTS, 7e9, 70e9):
        for g in (8, 1024):
            print(f'  {bonito(n):>14s}, {g:5d} GPUs | {2 * (g - 1) / g * 2 * n / 1e9:9.3f} GB')


def split():
    n = 7e9
    print('7 bilhões de weights, 64 GPUs, paralelismo de dados: cálculo e troca por passo')
    print('tokens por GPU | cálculo | troca dentro do servidor | troca entre servidores')
    troca = 2 * 63 / 64 * 2 * n                        # bytes enviados por GPU no all-reduce em anel
    for t in (32768, 8192, 2048):
        calculo = 6 * n * t / FLOPS_EFETIVOS
        print(f'{t:14d} | {calculo:6.2f} s | {troca / BANDA_DENTRO:6.2f} s | {troca / BANDA_ENTRE:6.2f} s')
    n = 70e9
    print(f'modelo de 70 bilhões: {16 * n / 1e9:.0f} GB de estado de treino, 16 bytes por weight')
    print('modo, com 64 GPUs | o que cada GPU guarda | o que custa')
    print(f'cópias inteiras | {16 * n / 1e9:6.0f} GB | não cabe em {MEMORIA_GPU / 1e9:.0f} GB')
    print(f'estado dividido entre as 64 | {16 * n / 64 / 1e9:6.1f} GB | troca 1,5 vez a do paralelismo de dados')
    print(f'matrizes divididas em 8 | {16 * n / 8 / 1e9:6.1f} GB | troca em cada camada: só dentro do servidor')
    print(f'matrizes em 8, camadas em 8 | {16 * n / 64 / 1e9:6.1f} GB | GPUs paradas no início e no fim')
    print('estágios | lotes por passo | tempo parado = (estágios - 1) / (lotes + estágios - 1)')
    for m in (8, 32, 128):
        print(f'{8:8d} | {m:3d} | {7 / (m + 7):.1%}')


def main():
    ops = {'flops': flops, 'chinchilla': chinchilla, 'memory': memory, 'parallel': parallel, 'split': split}
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=list(ops))
    ops[ap.parse_args().operacao]()


if __name__ == '__main__':
    main()
