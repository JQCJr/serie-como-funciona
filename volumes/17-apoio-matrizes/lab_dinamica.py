"""Laboratório de dinâmica e previsão. Execute com Python 3, sem instalar pacotes.

Os comandos são conhecidos antes da previsão. A referência simula dois sensores
em graus Celsius acima do ambiente. O alvo de um passo da origem t é o estado t+1.
"""
import argparse
from math import sqrt
from random import Random
from statistics import mean, median

COMANDOS = (0, 0, 0, 0, 1, 0, 2, 0, 0, 1, 1, 0, 2, 0, 0, 1, 0, 2, 0, 0)
ORIGENS = range(12, 18)


def passo(estado, comando, acoplamento):
    """Avança um ciclo. Só o primeiro motor recebe o comando diretamente."""
    a, b = estado
    return (0.5 * a + acoplamento * b + comando,
            acoplamento * a + 0.5 * b)


def simular(mudar=False):
    """No cenário alternativo, o acoplamento muda de 0,25 para 0,35 em t=12."""
    estados = [(4.0, 0.0)]
    for t, comando in enumerate(COMANDOS):
        c = 0.35 if mudar and t >= 12 else 0.25
        estados.append(passo(estados[-1], comando, c))
    return estados


def prever(estado, comandos, metodo):
    """Usa apenas o estado da origem e a programação dos comandos seguintes."""
    if metodo == 'persistencia':
        return estado
    if metodo != 'matriz':
        raise ValueError('Escolha persistencia ou matriz')
    for comando in comandos:
        estado = passo(estado, comando, 0.20)
    return estado


def erros(estados, horizonte, metodo):
    """Uma linha por origem e uma coluna por sensor. Sinal = previsão menos leitura."""
    linhas = []
    for t in ORIGENS:
        previsao = prever(estados[t], COMANDOS[t:t + horizonte], metodo)
        alvo = estados[t + horizonte]
        linhas.append(tuple(p - real for p, real in zip(previsao, alvo)))
    return linhas


def metricas(valores):
    valores = list(valores)
    return (mean(abs(x) for x in valores), sqrt(mean(x*x for x in valores)),
            mean(valores))


def imprimir(mudar=False):
    estados = simular(mudar)
    print('Acoplamento alterado a partir de t=12' if mudar else 'Regime de referência')
    print('h  método        sensor    MAE    RMSE    média assinada (°C)')
    for h in (1, 3):
        for metodo in ('persistencia', 'matriz'):
            linhas = erros(estados, h, metodo)
            for j, nome in enumerate(('A', 'B')):
                mae, rmse, media = metricas(linha[j] for linha in linhas)
                print(f'{h}  {metodo:12}  {nome}    {mae:7.4f} {rmse:7.4f} {media:9.4f}')
    return estados


def ajustar_por_qr(entradas, alvos):
    """Mínimos quadrados com rotações de Givens, para estas matrizes de posto completo."""
    from math import hypot
    n, d, saidas = len(entradas), len(entradas[0]), len(alvos[0])
    if len(alvos) != n or n < d:
        raise ValueError('São necessárias pelo menos tantas observações quanto weights.')
    ampliada = [list(x) + list(y) for x, y in zip(entradas, alvos)]
    escala = max(abs(v) for x in entradas for v in x)
    for j in range(d):
        for i in range(j + 1, n):
            a, b = ampliada[j][j], ampliada[i][j]
            if b == 0:
                continue
            norma = hypot(a, b)
            cos, sen = a / norma, b / norma
            for k in range(j, d + saidas):
                cima, baixo = ampliada[j][k], ampliada[i][k]
                ampliada[j][k] = cos * cima + sen * baixo
                ampliada[i][k] = -sen * cima + cos * baixo
        if abs(ampliada[j][j]) <= 1e-12 * escala:
            raise ValueError('As colunas do treino não permitem identificar todos os weights.')
    pesos = [[0.0] * saidas for _ in range(d)]
    for j in reversed(range(d)):
        for k in range(saidas):
            soma = sum(ampliada[j][i] * pesos[i][k] for i in range(j + 1, d))
            pesos[j][k] = (ampliada[j][d+k] - soma) / ampliada[j][j]
    return pesos


def janela_a(anterior, atual, comando_anterior, comando_atual, atrasos):
    if atrasos == 1:
        return (atual, comando_atual)
    if atrasos == 2:
        return (atual, anterior, comando_atual, comando_anterior)
    raise ValueError('Use um ou dois atrasos.')


def treinar(historico, comandos):
    """Recebe somente estados 0 a 8 e comandos 0 a 7 no protocolo do guia."""
    if len(comandos) != len(historico) - 1:
        raise ValueError('Forneça um comando por transição no treino.')
    origens = range(1, len(historico)-1)
    y = [historico[t+1] for t in origens]
    x = [(*historico[t], comandos[t]) for t in origens]
    matriz = ajustar_por_qr(x, y)
    modelos_a = {}
    for atrasos in (1, 2):
        x = [janela_a(historico[t-1][0], historico[t][0],
                      comandos[t-1], comandos[t], atrasos) for t in origens]
        colunas = ajustar_por_qr(x, [(a,) for a, b in y])
        modelos_a[atrasos] = tuple(linha[0] for linha in colunas)
    return matriz, modelos_a


def prever_estado(estado, comandos, matriz):
    for comando in comandos:
        entrada = (*estado, comando)
        estado = tuple(sum(x * w for x, w in zip(entrada, coluna)) for coluna in zip(*matriz))
    return estado


def prever_a(anterior, atual, comando_anterior, comandos, atrasos, pesos):
    """Cada novo passo reutiliza a previsão anterior, sem ler estados intermediários."""
    for comando in comandos:
        x = janela_a(anterior, atual, comando_anterior, comando, atrasos)
        previsto = sum(v * w for v, w in zip(x, pesos))
        anterior, atual, comando_anterior = atual, previsto, comando
    return atual


def escolher_atraso(estados_ate_12, comandos_ate_11, modelos_a):
    erros_validacao = {}
    for atrasos, pesos in modelos_a.items():
        diferencas = []
        for t in range(8, 12):
            pred = prever_a(estados_ate_12[t-1][0], estados_ate_12[t][0], comandos_ate_11[t-1],
                            comandos_ate_11[t:t+1], atrasos, pesos)
            diferencas.append(pred - estados_ate_12[t+1][0])
        erros_validacao[atrasos] = metricas(diferencas)[0]
    escolhido = min(erros_validacao, key=erros_validacao.get)
    return escolhido, erros_validacao


def comparar_futuros(estados, matriz, atrasos, pesos, horizonte):
    """Erros em A, por método, na mesma ordem das seis origens de teste."""
    resultado = {'persistência': [], 'estado aprendido': [], 'janela aprendida': []}
    for t in ORIGENS:
        agenda = COMANDOS[t:t+horizonte]
        alvo = estados[t+horizonte][0]
        estimativa = prever_a(estados[t-1][0], estados[t][0], COMANDOS[t-1],
                              agenda, atrasos, pesos)
        resultado['persistência'].append(estados[t][0] - alvo)
        resultado['estado aprendido'].append(prever_estado(estados[t], agenda, matriz)[0] - alvo)
        resultado['janela aprendida'].append(estimativa - alvo)
    return resultado


def projeto_final():
    referencia = simular()
    matriz, modelos = treinar(referencia[:9], COMANDOS[:8])
    atrasos, validacao = escolher_atraso(referencia[:13], COMANDOS[:12], modelos)
    print('\nAjuste com sete transições, alvos 2 a 8')
    print('W com linhas para a, b e u, e colunas para A e B')
    for linha in matriz:
        print(' '.join(f'{round(v, 4) or 0.0:8.4f}' for v in linha))
    print('Weights da janela de dois atrasos:', ' '.join(f'{v:.4f}' for v in modelos[2]))
    print('MAE de validação em A (°C), alvos 9 a 12')
    for k, valor in validacao.items():
        print(f'{k} atraso(s): {valor:.4f}')
    print('Janela escolhida:', atrasos, 'atraso(s)')
    print('\nTeste em A com weights congelados, origens 12 a 17, MAE em °C')
    for nome, estados in [('original', referencia), ('alterado', simular(True))]:
        for h in (1, 3):
            for metodo, diferencas in comparar_futuros(estados, matriz, atrasos, modelos[atrasos], h).items():
                print(f'{nome:8}  h={h}  {metodo:18}  {metricas(diferencas)[0]:.4f}')
    print('\nSensor B no regime original, h=3, erro = previsão menos leitura (°C)')
    print('origem   persistência   matriz 0,20')
    pares = zip(ORIGENS, erros(referencia, 3, 'persistencia'), erros(referencia, 3, 'matriz'))
    for t, ep, em in pares:
        print(f'{t:5}    {ep[1]:+10.4f}    {em[1]:+10.4f}')


def ensaio_com_ruido(sigma, sorteios=300):
    """Repete o projeto com erro gaussiano de desvio sigma em cada leitura dos dois sensores."""
    referencia = simular()
    nomes = ('persistência', 'estado aprendido', 'janela de 2 atrasos', 'janela de 1 atraso')
    maes = {h: {n: [] for n in nomes} for h in (1, 3)}
    escolhas = {1: 0, 2: 0}
    pesos2 = []
    for semente in range(sorteios):
        rng = Random(2000 + semente)
        lido = [(a + rng.gauss(0, sigma), b + rng.gauss(0, sigma)) for a, b in referencia]
        matriz, modelos = treinar(lido[:9], COMANDOS[:8])
        escolhido, _ = escolher_atraso(lido[:13], COMANDOS[:12], modelos)
        escolhas[escolhido] += 1
        pesos2.append(modelos[2])
        for h in (1, 3):
            dois = comparar_futuros(lido, matriz, 2, modelos[2], h)
            um = comparar_futuros(lido, matriz, 1, modelos[1], h)
            maes[h]['persistência'].append(metricas(dois['persistência'])[0])
            maes[h]['estado aprendido'].append(metricas(dois['estado aprendido'])[0])
            maes[h]['janela de 2 atrasos'].append(metricas(dois['janela aprendida'])[0])
            maes[h]['janela de 1 atraso'].append(metricas(um['janela aprendida'])[0])
    dp = [sqrt(mean((p[j] - mean(q[j] for q in pesos2))**2 for p in pesos2)) for j in range(4)]
    return {h: {n: median(v) for n, v in maes[h].items()} for h in (1, 3)}, escolhas, dp


def imprimir_ruido(sigma, sorteios):
    medianas, escolhas, dp = ensaio_com_ruido(sigma, sorteios)
    print(f'Ruído de leitura com desvio {sigma:g} °C, {sorteios} sorteios, regime original')
    print('MAE mediano em A (°C)       1 ciclo   3 ciclos')
    for nome in medianas[1]:
        print(f'{nome:24}  {medianas[1][nome]:8.4f}  {medianas[3][nome]:8.4f}')
    print('Atrasos escolhidos na validação:', f'1 atraso em {escolhas[1]}, 2 atrasos em {escolhas[2]}')
    print('Desvio dos quatro weights da janela de 2 atrasos entre sorteios:', ' '.join(f'{v:.3f}' for v in dp))



def principal():
    serie = imprimir()
    print()
    imprimir(mudar=True)
    print('\nDados do ensaio de referência')
    print(' t   u[t]      a[t]      b[t]  (°C acima do ambiente)')
    for t, (a, b) in enumerate(serie):
        u = COMANDOS[t] if t < len(COMANDOS) else '-'
        print(f'{t:2}   {u!s:4}   {a:7.4f}   {b:7.4f}')
    projeto_final()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--noise', dest='ruido', type=float, default=None, help='desvio do erro de leitura em °C; repete o projeto em vários sorteios')
    parser.add_argument('--draws', dest='sorteios', type=int, default=300)
    args = parser.parse_args()
    if args.ruido is None:
        principal()
    elif args.ruido < 0 or args.sorteios < 2:
        parser.error('Use um desvio não negativo e ao menos dois sorteios.')
    else:
        imprimir_ruido(args.ruido, args.sorteios)
