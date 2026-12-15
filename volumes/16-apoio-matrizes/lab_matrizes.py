"""Experimento de duas colunas. Execute com Python 3 e a biblioteca padrão."""
import argparse
from math import fsum, hypot, isfinite, sqrt
from random import Random

RAIZ2 = sqrt(2)
PENALIDADES = (0.0, 0.0004, 0.001, 0.01, 0.1)


def amostras(grupos, semente, beta, erro=0.0):
    """Devolve linhas (a, b, y). y é o desvio de energia em Wh."""
    rng = Random(semente)
    linhas = []
    for _ in range(grupos):
        amplitude = rng.uniform(0.6, 1.4)
        for sinal_u in (-1, 1):
            for sinal_q in (-1, 1):
                u = sinal_u * amplitude
                q = sinal_q * amplitude
                v = beta * q
                a, b = (u+v)/RAIZ2, (u-v)/RAIZ2
                y = 2*a + b + erro*q
                linhas.append((a, b, y))
    return linhas


def ajustar(linhas, penalidade=0.0):
    """Solução nas direções ortogonais do desenho balanceado deste livro."""
    rot = [((a+b)/RAIZ2, (a-b)/RAIZ2, y) for a, b, y in linhas]
    n = len(rot)
    pesos = []
    for j in (0, 1):
        energia = fsum(row[j]**2 for row in rot)
        denominador = energia + n*penalidade
        numerador = fsum(row[j]*row[2] for row in rot)
        # Em beta zero, o coeficiente nulo dá a solução de menor norma.
        pesos.append(numerador/denominador if denominador else 0.0)
    u, v = pesos
    return (u+v)/RAIZ2, (u-v)/RAIZ2


def rmse(pesos, linhas):
    wa, wb = pesos
    return sqrt(fsum((wa*a + wb*b - y)**2 for a, b, y in linhas)/len(linhas))


def valores_singulares(linhas):
    """As colunas rotacionadas são ortogonais neste experimento."""
    su = sqrt(fsum(((a+b)/RAIZ2)**2 for a, b, _ in linhas))
    sv = sqrt(fsum(((a-b)/RAIZ2)**2 for a, b, _ in linhas))
    return tuple(sorted((su, sv), reverse=True))


def executar(beta=0.02, erro=0.04):
    treino = amostras(32, 17, beta, erro)
    limpo = amostras(32, 17, beta)
    validacao = amostras(16, 23, 1.0)
    candidatos = []
    for penalidade in PENALIDADES:
        w = ajustar(treino, penalidade)
        candidatos.append((penalidade, w, rmse(w, validacao)))
    # Empates favorecem o primeiro valor da grade, em ordem crescente.
    escolhido = min(candidatos, key=lambda tripla: tripla[2])
    teste_estreito = amostras(32, 41, beta)
    teste_amplo = amostras(32, 53, 1.0)
    modelos = [('OLS limpo', ajustar(limpo)), ('OLS perturbado', ajustar(treino)),
               ('Ridge escolhido', escolhido[1])]
    avaliacao = [(nome, w, rmse(w, teste_estreito), rmse(w, teste_amplo))
                 for nome, w in modelos]
    varredura = []
    for largura in (1.0, 0.20, 0.05, 0.02, 0.0):
        x0 = amostras(32, 17, largura)
        x1 = amostras(32, 17, largura, erro)
        a0, b0 = ajustar(x0)
        a1, b1 = ajustar(x1)
        maior, menor = valores_singulares(x0)
        kappa = maior/menor if menor else float('inf')
        varredura.append((largura, kappa, hypot(a1-a0, b1-b0)))
    return candidatos, escolhido, avaliacao, varredura, valores_singulares(treino)


def escolher(treino, validacao):
    """Devolve (lambda, weights) de menor RMSE na validação; empates favorecem o menor lambda."""
    candidatos = [(p, ajustar(treino, p)) for p in PENALIDADES]
    return min(candidatos, key=lambda par: rmse(par[1], validacao))


def ensaios(beta=0.02, erro=0.04, sorteios=200):
    """Três perguntas sobre o resultado do ridge: sinal do erro, validação e tipo de ruído."""
    teste_amplo = amostras(32, 53, 1.0)
    saida = {'sinal': [], 'validacao': []}
    for e in (erro, -erro):
        treino = amostras(32, 17, beta, e)
        lam, w = escolher(treino, amostras(16, 23, 1.0))
        saida['sinal'].append((e, lam, w, rmse(ajustar(treino), teste_amplo), rmse(w, teste_amplo)))
    treino = amostras(32, 17, beta, erro)
    for nome, validacao in (('ampla, alvos limpos', amostras(16, 23, 1.0)),
                            ('estreita, alvos limpos', amostras(16, 23, beta)),
                            ('estreita, mesmo erro do treino', amostras(16, 23, beta, erro))):
        lam, w = escolher(treino, validacao)
        saida['validacao'].append((nome, lam, w, rmse(w, teste_amplo)))
    base = amostras(32, 17, beta)
    validacao = amostras(16, 23, 1.0)
    mudancas, escolhas, ols, ridge = [], {}, [], []
    for semente in range(sorteios):
        rng = Random(1000 + semente)
        treino = [(a, b, y + rng.gauss(0, abs(erro))) for a, b, y in base]
        w = ajustar(treino)
        mudancas.append(hypot(w[0] - 2, w[1] - 1))
        lam, wr = escolher(treino, validacao)
        escolhas[lam] = escolhas.get(lam, 0) + 1
        ols.append(rmse(w, teste_amplo))
        ridge.append(rmse(wr, teste_amplo))
    mudancas.sort()
    saida['ruido'] = {'mediana': mudancas[sorteios // 2], 'p90': mudancas[int(0.9 * sorteios)],
                      'escolhas': sorted(escolhas.items()), 'ols': fsum(ols) / sorteios,
                      'ridge': fsum(ridge) / sorteios, 'sorteios': sorteios, 'mudancas': mudancas}
    return saida


def imprimir_ensaios(beta, erro):
    r = ensaios(beta, erro)
    print('1. O sinal do erro estruturado')
    print('erro      lambda   wA        wB        RMSE amplo sem penalidade   com ridge (Wh)')
    for e, lam, (a, b), sem, com in r['sinal']:
        print('%+.2fq   %.4f   %8.5f  %8.5f   %10.6f                 %.6f' % (e, lam, a, b, sem, com))
    print('2. De onde vem a validação (treino com erro %+.2fq)' % erro)
    for nome, lam, (a, b), ra in r['validacao']:
        print('%-32s lambda %.4f   weights %8.5f %8.5f   RMSE amplo %.6f' % (nome, lam, a, b, ra))
    ru = r['ruido']
    print('3. Ruído gaussiano independente de desvio %.2f Wh, %d sorteios' % (abs(erro), ru['sorteios']))
    print('Mudança dos weights em relação a (2, 1): mediana %.4f, percentil 90 %.4f Wh/min' % (ru['mediana'], ru['p90']))
    print('Lambda escolhido e número de sorteios:', ru['escolhas'])
    print('RMSE amplo médio: sem penalidade %.4f, com ridge %.4f Wh' % (ru['ols'], ru['ridge']))



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--beta', type=float, default=0.02, help='largura da direção de contraste (0 a 1)')
    parser.add_argument('--error', dest='erro', type=float, default=0.04, help='amplitude do erro estruturado em Wh')
    parser.add_argument('--trials', dest='ensaios', action='store_true', help='três ensaios sobre o resultado do ridge')
    args = parser.parse_args()
    if not 0 <= args.beta <= 1 or not isfinite(args.erro):
        parser.error('Use beta entre 0 e 1 e um erro finito.')
    if args.ensaios:
        imprimir_ensaios(args.beta, args.erro)
        return
    grade, melhor, resultados, varredura, sigmas = executar(args.beta, args.erro)
    print('Treino: 128 | validação: 64 | cada teste: 128')
    print('Valores singulares: %.6f e %.6f' % sigmas)
    print('Lambda   RMSE de validação (Wh)')
    for penalidade, _, valor in grade:
        print('%7.4f   %.6f' % (penalidade, valor))
    print('Lambda escolhido: %.4f' % melhor[0])
    print('Modelo              wA         wB      RMSE estreito   RMSE amplo (Wh)')
    for nome, (a, b), re, ra in resultados:
        print('%-16s %9.5f  %9.5f    %10.6f   %10.6f' % (nome, a, b, re, ra))
    print('Beta     condição de X    norma da mudança dos weights*')
    for beta, kappa, mudanca in varredura:
        print('%5.2f    %11.3f         %.6f' % (beta, kappa, mudanca))
    print('* Norma da diferença entre o vetor ajustado com erro e o ajustado sem erro.')


if __name__ == '__main__':
    main()
