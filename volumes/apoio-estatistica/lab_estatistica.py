"""Laboratórios do guia Estatística para machine learning. Requer Python 3.8+.

Exemplos no terminal:
    python3 lab_estatistica.py sample
    python3 lab_estatistica.py regression
    python3 lab_estatistica.py alarms --fn-cost 2
    python3 lab_estatistica.py alarms --slots 8
    python3 lab_estatistica.py bootstrap
    python3 lab_estatistica.py permutation
    python3 lab_estatistica.py degrees
    python3 lab_estatistica.py logistic
    python3 lab_estatistica.py uncertainty
    python3 lab_estatistica.py stability
    python3 lab_estatistica.py cases
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, comb, exp, isfinite, log, sqrt
from random import Random
from statistics import mean, stdev
from typing import NamedTuple

ENERGIA = (18, 19, 20, 20, 21, 22, 24, 32)
X = (0, 1, 2, 3, 4)
Y = (11, 11, 14, 15, 19)
Z_95 = 1.959963984540054


def wilson(k, n, z=Z_95):
    """Intervalo de Wilson para k eventos em n observações Bernoulli."""
    p = k / n
    denominador = 1 + z**2 / n
    centro = (p + z**2 / (2 * n)) / denominador
    raio = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominador
    return max(0, centro - raio), min(1, centro + raio)


def cobertura(n=20, p=0.1, repeticoes=4000, semente=17):
    """Experimento 1. Mantemos o risco e sorteamos muitas amostras de n peças."""
    rng = Random(semente)
    contagens = Counter()
    for _ in range(repeticoes):
        defeitos = sum(rng.random() < p for _ in range(n))
        contagens[defeitos] += 1

    acertos_wald = 0
    acertos_wilson = 0
    for k, frequencia in contagens.items():
        estimativa = k / n
        margem = Z_95 * sqrt(estimativa * (1 - estimativa) / n)
        if estimativa - margem <= p <= estimativa + margem:
            acertos_wald += frequencia
        inferior, superior = wilson(k, n)
        if inferior <= p <= superior:
            acertos_wilson += frequencia
    return contagens, (acertos_wald / repeticoes, acertos_wilson / repeticoes)


def ajustar(x, y):
    """Reta com intercepto, para pelo menos dois valores distintos de x."""
    media_x, media_y = mean(x), mean(y)
    soma_produtos = sum((a - media_x) * (b - media_y) for a, b in zip(x, y))
    soma_quadrados = sum((a - media_x)**2 for a in x)
    inclinacao = soma_produtos / soma_quadrados
    return media_y - inclinacao * media_x, inclinacao


def regressao(semente=17, repeticoes=4000):
    """Experimento 2. Os minutos são fixos e os cinco erros mudam em cada ajuste."""
    rng = Random(semente)
    inclinacoes = []
    for _ in range(repeticoes):
        consumos = [10 + 2 * x + rng.gauss(0, 2) for x in X]
        _, inclinacao = ajustar(X, consumos)
        inclinacoes.append(inclinacao)
    return inclinacoes


class Avaliacao(NamedTuple):
    vp: int
    fp: int
    fn: int
    vn: int
    custo: float
    brier: float


def fabricar(semente=29, alterado=False):
    """Trinta dias de 24 peças. A alteração afeta apenas os dias 20 a 29."""
    rng = Random(semente)
    dados = []
    for dia in range(30):
        probabilidades = (0.02, 0.15, 0.55)
        if alterado and dia >= 20:
            probabilidades = (0.07, 0.27, 0.65)
        for _ in range(24):
            faixa = rng.choices(range(3), weights=(6, 3, 1))[0]
            defeito = int(rng.random() < probabilidades[faixa])
            dados.append((dia, faixa, defeito))
    return dados


def riscos(treino):
    """Média posterior Beta(1,1) em cada uma das três faixas."""
    por_faixa = []
    for faixa in range(3):
        rotulos = [rotulo for _, grupo, rotulo in treino if grupo == faixa]
        por_faixa.append((sum(rotulos) + 1) / (len(rotulos) + 2))
    return por_faixa


def pontuar(dados, probabilidades, inspecoes, custo_fn):
    """Os rótulos entram depois de definidos os índices que recebem inspeção."""
    vp = fp = fn = vn = 0
    soma_erros_quadraticos = 0.0
    for indice, (_, faixa, rotulo) in enumerate(dados):
        risco = probabilidades[faixa]
        soma_erros_quadraticos += (risco - rotulo)**2
        if indice in inspecoes:
            vp += rotulo
            fp += 1 - rotulo
        else:
            fn += rotulo
            vn += 1 - rotulo
    return Avaliacao(vp, fp, fn, vn, fp + custo_fn * fn, soma_erros_quadraticos / len(dados))


def avaliar(dados, probabilidades, limiar, custo_fn=5):
    inspecoes = {i for i, (_, faixa, _) in enumerate(dados) if probabilidades[faixa] >= limiar}
    return pontuar(dados, probabilidades, inspecoes, custo_fn)


class Auditoria(NamedTuple):
    sem_limite: Avaliacao
    com_vagas: Avaliacao
    brier_constante: float
    alarmes_por_dia: dict


def auditar(dados, probabilidades, limiar, custo_fn, vagas, referencia):
    """Fila fechada ao fim de cada dia. Empates seguem a ordem de chegada."""
    if vagas < 0:
        raise ValueError('A capacidade diária deve ser zero ou positiva.')
    filas = defaultdict(list)
    for indice, (dia, faixa, _) in enumerate(dados):
        fila = filas[dia]
        risco = probabilidades[faixa]
        if risco >= limiar:
            fila.append((risco, indice))

    inspecoes = set()
    demanda = {}
    for dia, fila in filas.items():
        demanda[dia] = len(fila)
        fila.sort(key=lambda item: (-item[0], item[1]))
        inspecoes.update(indice for _, indice in fila[:vagas])

    return Auditoria(
        avaliar(dados, probabilidades, limiar, custo_fn),
        pontuar(dados, probabilidades, inspecoes, custo_fn),
        mean((referencia - rotulo)**2 for _, _, rotulo in dados),
        demanda,
    )


def simular_operacao(semente=29, custo_fn=5, vagas=8):
    """A validação escolhe o corte. O risco de referência vem apenas do treino."""
    dados = fabricar(semente)
    treino = [linha for linha in dados if linha[0] < 12]
    validacao = [linha for linha in dados if 12 <= linha[0] < 20]
    teste = [linha for linha in dados if linha[0] >= 20]
    probabilidades = riscos(treino)

    # Zero inclui todas as faixas. Um exclui todas, pois os riscos são suavizados.
    cortes = [0.0] + sorted(set(probabilidades))[1:] + [1.0]
    tabela = [(c, avaliar(validacao, probabilidades, c, custo_fn)) for c in cortes]
    # Empate de custo: escolhemos o maior corte para reduzir a fila.
    melhor, _ = min(tabela, key=lambda linha: (linha[1].custo, -linha[0]))
    referencia = mean(rotulo for _, _, rotulo in treino)
    teste_alterado = [linha for linha in fabricar(semente, True) if linha[0] >= 20]
    original = auditar(teste, probabilidades, melhor, custo_fn, vagas, referencia)
    alterado = auditar(teste_alterado, probabilidades, melhor, custo_fn, vagas, referencia)
    return probabilidades, tabela, melhor, original, alterado


def estudo(semente=29, custo_fn=5):
    """Resumo do corte sem limite de capacidade, como no laboratório original."""
    riscos_estimados, tabela, corte, original, alterado = simular_operacao(semente, custo_fn)
    return riscos_estimados, tabela, corte, original.sem_limite, alterado.sem_limite


# ---------------------------------------------------------------- edição ampliada

def cobertura_exata(n, p=0.1):
    """Cobertura de Wald e de Wilson somando a binomial, sem sorteio."""
    wald = wil = 0.0
    for k in range(n + 1):
        prob = comb(n, k) * p**k * (1 - p)**(n - k)
        estimativa = k / n
        margem = Z_95 * sqrt(estimativa * (1 - estimativa) / n)
        if estimativa - margem <= p <= estimativa + margem:
            wald += prob
        inferior, superior = wilson(k, n)
        if inferior <= p <= superior:
            wil += prob
    return wald, wil


def mediana(valores):
    v = sorted(valores)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def bootstrap(dados=ENERGIA, repeticoes=5000, semente=17):
    """Reamostra os oito consumos com reposição e guarda média e mediana."""
    rng = Random(semente)
    medias, medianas = [], []
    for _ in range(repeticoes):
        amostra = [rng.choice(dados) for _ in dados]
        medias.append(mean(amostra))
        medianas.append(mediana(amostra))
    medias.sort()
    medianas.sort()
    a, b = int(0.025 * repeticoes), int(0.975 * repeticoes) - 1
    return {'ep_media': stdev(medias), 'ep_mediana': stdev(medianas),
            'ic_media': (medias[a], medias[b]), 'ic_mediana': (medianas[a], medianas[b]),
            'medianas': Counter(medianas)}


def permutacao(primeiro=(1, 2, 3), segundo=(4, 5, 6)):
    """Todas as alocações possíveis de seis ciclos em dois grupos de três."""
    todos = primeiro + segundo
    observada = mean(segundo) - mean(primeiro)
    diferencas = []
    for grupo in combinations(range(len(todos)), len(primeiro)):
        a = [todos[i] for i in grupo]
        b = [todos[i] for i in range(len(todos)) if i not in grupo]
        diferencas.append(mean(b) - mean(a))
    extremas = sum(abs(d) >= abs(observada) - 1e-12 for d in diferencas)
    return observada, Counter(round(d, 4) for d in diferencas), extremas, len(diferencas)


def resolver(matriz, vetor):
    """Eliminação de Gauss com pivô parcial."""
    n = len(vetor)
    m = [linha[:] + [vetor[i]] for i, linha in enumerate(matriz)]
    for c in range(n):
        pivo = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[pivo] = m[pivo], m[c]
        for r in range(c + 1, n):
            fator = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= fator * m[c][k]
    solucao = [0.0] * n
    for r in range(n - 1, -1, -1):
        solucao[r] = (m[r][n] - sum(m[r][k] * solucao[k] for k in range(r + 1, n))) / m[r][r]
    return solucao


def polinomio(x, y, grau):
    """Mínimos quadrados para um polinômio; x é recentrado em 2 para estabilidade numérica."""
    u = [a - 2 for a in x]
    matriz = [[sum(v**(i + j) for v in u) for j in range(grau + 1)] for i in range(grau + 1)]
    vetor = [sum(b * v**i for v, b in zip(u, y)) for i in range(grau + 1)]
    return resolver(matriz, vetor)


def prever_polinomio(coeficientes, x):
    return sum(c * (x - 2)**i for i, c in enumerate(coeficientes))


def rmse(coeficientes, x, y):
    return sqrt(mean((prever_polinomio(coeficientes, a) - b)**2 for a, b in zip(x, y)))


def curva_consumo(x):
    """Gerador do ensaio de graus: uma reta com um pouco de curvatura."""
    return 10 + 2 * x + 0.5 * x * x


X_GRAUS = tuple(4 * i / 14 for i in range(15))       # quinze durações entre 0 e 4 minutos
GRAUS = (0, 1, 2, 3, 4, 5, 6)


def um_ensaio_de_graus(semente, sigma=1.0, partes=5, n_teste=2000):
    rng = Random(semente)
    y = [curva_consumo(a) + rng.gauss(0, sigma) for a in X_GRAUS]
    x_teste = [rng.uniform(0, 4) for _ in range(n_teste)]
    y_teste = [curva_consumo(a) + rng.gauss(0, sigma) for a in x_teste]
    linhas = []
    for grau in GRAUS:
        coef = polinomio(X_GRAUS, y, grau)
        erros = []
        for parte in range(partes):                    # validação cruzada: cada ponto fica de fora uma vez
            dentro = [i for i in range(len(y)) if i % partes != parte]
            fora = [i for i in range(len(y)) if i % partes == parte]
            c = polinomio([X_GRAUS[i] for i in dentro], [y[i] for i in dentro], grau)
            erros += [(prever_polinomio(c, X_GRAUS[i]) - y[i])**2 for i in fora]
        linhas.append((grau, rmse(coef, X_GRAUS, y), sqrt(mean(erros)), rmse(coef, x_teste, y_teste)))
    return linhas


def graus(semente=17, repeticoes=200):
    """Erro de treino, de cross-validation e de teste por grau; depois, o mesmo em várias coletas."""
    base = um_ensaio_de_graus(semente)
    escolhas = Counter()
    soma_teste = [0.0] * len(GRAUS)
    teste_do_escolhido = []
    for s in range(1000, 1000 + repeticoes):
        linhas = um_ensaio_de_graus(s, n_teste=400)
        escolhido = min(linhas, key=lambda l: l[2])[0]
        escolhas[escolhido] += 1
        teste_do_escolhido.append(linhas[escolhido][3])
        for i, l in enumerate(linhas):
            soma_teste[i] += l[3]
    return base, escolhas, [v / repeticoes for v in soma_teste], mean(teste_do_escolhido)


def sigmoide(z):
    if z >= 0:
        return 1 / (1 + exp(-z))
    e = exp(z)
    return e / (1 + e)


A_REAL, B_REAL = -3.0, 1.6
CORTES_FAIXA = (0.2533, 1.2816)                      # quantis de 60% e 90% da normal padrão


def fabricar_continuo(semente=29):
    """Trinta dias de 24 peças. A vibração v é contínua e o risco é sigmoide(-3 + 1,6 v)."""
    rng = Random(semente)
    dados = []
    for dia in range(30):
        for _ in range(24):
            v = rng.gauss(0, 1)
            dados.append((dia, v, int(rng.random() < sigmoide(A_REAL + B_REAL * v))))
    return dados


def faixa_de(v):
    return sum(v >= corte for corte in CORTES_FAIXA)


def ajustar_logistica(x, y, passos=3000, taxa=0.5):
    """Gradient descent na loss logarítmica média, com x padronizado no treino."""
    centro, escala = mean(x), stdev(x)
    u = [(v - centro) / escala for v in x]
    a = b = 0.0
    trajetoria = []
    for passo in range(passos + 1):
        p = [sigmoide(a + b * v) for v in u]
        perda = -mean(log(q) if r else log(1 - q) for q, r in zip(p, y))
        if passo in (0, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 3000):
            trajetoria.append((passo, perda))
        ga = mean(q - r for q, r in zip(p, y))
        gb = mean((q - r) * v for q, r, v in zip(p, y, u))
        a, b = a - taxa * ga, b - taxa * gb
    return a - b * centro / escala, b / escala, trajetoria


def perda_log(p, y):
    return -mean(log(q) if r else log(1 - q) for q, r in zip(p, y))


def brier(p, y):
    return mean((q - r)**2 for q, r in zip(p, y))


def auc(p, y):
    positivos = [q for q, r in zip(p, y) if r]
    negativos = [q for q, r in zip(p, y) if not r]
    vitorias = sum((a > b) + 0.5 * (a == b) for a in positivos for b in negativos)
    return vitorias / (len(positivos) * len(negativos))


def custo_no_corte(p, y, corte=1 / 6, custo_fn=5):
    fp = sum(q >= corte and not r for q, r in zip(p, y))
    fn = sum(q < corte and r for q, r in zip(p, y))
    return fp + custo_fn * fn


def comparar_previsores(semente, passos=3000):
    dados = fabricar_continuo(semente)
    treino = [l for l in dados if l[0] < 12]
    teste = [l for l in dados if l[0] >= 20]
    a, b, trajetoria = ajustar_logistica([l[1] for l in treino], [l[2] for l in treino], passos)
    taxa = mean(l[2] for l in treino)
    por_faixa = []
    for f in range(3):
        rot = [l[2] for l in treino if faixa_de(l[1]) == f]
        por_faixa.append((sum(rot) + 1) / (len(rot) + 2))
    y = [l[2] for l in teste]
    previsores = {
        'constante': [taxa for _ in teste],
        'faixas': [por_faixa[faixa_de(l[1])] for l in teste],
        'logistica': [sigmoide(a + b * l[1]) for l in teste],
        'gerador': [sigmoide(A_REAL + B_REAL * l[1]) for l in teste],
    }
    tabela = {nome: (perda_log(p, y), brier(p, y), auc(p, y), custo_no_corte(p, y)) for nome, p in previsores.items()}
    # calibração da logística em quatro grupos de sessenta peças, por ordem de risco
    ordem = sorted(range(len(teste)), key=lambda i: previsores['logistica'][i])
    calibracao = []
    for g in range(4):
        idx = ordem[g * 60:(g + 1) * 60]
        calibracao.append((mean(previsores['logistica'][i] for i in idx), sum(y[i] for i in idx), len(idx)))
    return {'a': a, 'b': b, 'trajetoria': trajetoria, 'taxa_treino': taxa, 'por_faixa': por_faixa,
            'tabela': tabela, 'calibracao': calibracao, 'defeitos_teste': sum(y), 'pecas_teste': len(y),
            'defeitos_treino': sum(l[2] for l in treino)}


def logistica(semente=29, fabricas=200):
    """Laboratório 4. Quatro previsores no mesmo teste e, depois, a média em muitas fábricas."""
    r = comparar_previsores(semente)
    somas = {nome: [0.0, 0.0, 0.0, 0.0] for nome in r['tabela']}
    vitorias = 0
    validas = 0
    for s in range(1, fabricas + 1):
        t = comparar_previsores(s, passos=300)
        if not 0 < t['defeitos_teste'] < t['pecas_teste']:
            continue
        validas += 1
        tab = t['tabela']
        vitorias += tab['logistica'][0] < tab['faixas'][0]
        for nome, linha in tab.items():
            for i, v in enumerate(linha):
                somas[nome][i] += v
    r['medias'] = {nome: [v / validas for v in linha] for nome, linha in somas.items()}
    r['fabricas'] = validas
    r['logistica_vence'] = vitorias
    return r


RISCOS_REAIS = (0.02, 0.15, 0.55)
MISTURA = (0.6, 0.3, 0.1)


def custo_esperado(custo_fn=5):
    """O que o gerador sabe: custo esperado por peça de cada política, com os riscos verdadeiros."""
    politicas = {'todas': (1, 1, 1), 'media e alta': (0, 1, 1), 'so alta': (0, 0, 1), 'nenhuma': (0, 0, 0)}
    saida = {}
    for nome, alerta in politicas.items():
        saida[nome] = sum(m * ((1 - r) if al else custo_fn * r) for m, r, al in zip(MISTURA, RISCOS_REAIS, alerta))
    return saida


def estabilidade(sementes=range(1, 401), custo_fn=5, vagas=8):
    """Repete o projeto em muitas fábricas simuladas para ver o que depende do sorteio."""
    escolhas = Counter()
    media_alta, so_alta, efeito_vagas = [], [], []
    for s in sementes:
        dados = fabricar(s)
        treino = [l for l in dados if l[0] < 12]
        validacao = [l for l in dados if 12 <= l[0] < 20]
        teste = [l for l in dados if l[0] >= 20]
        prob = riscos(treino)
        cortes = sorted(set(prob))
        if len(cortes) < 3:
            continue
        nomes = {0.0: 'todas', cortes[1]: 'media e alta', cortes[2]: 'so alta', 1.0: 'nenhuma'}
        tabela = [(c, avaliar(validacao, prob, c, custo_fn).custo) for c in (0.0, cortes[1], cortes[2], 1.0)]
        melhor = min(tabela, key=lambda linha: (linha[1], -linha[0]))[0]
        escolhas[nomes[melhor]] += 1
        media_alta.append(avaliar(teste, prob, cortes[1], custo_fn).custo)
        so_alta.append(avaliar(teste, prob, cortes[2], custo_fn).custo)
        resultado = auditar(teste, prob, cortes[1], custo_fn, vagas, 0.1)
        efeito_vagas.append(resultado.com_vagas.custo - resultado.sem_limite.custo)
    return {'fabricas': len(media_alta), 'escolhas': dict(escolhas),
            'media_alta': (mean(media_alta), stdev(media_alta)), 'so_alta': (mean(so_alta), stdev(so_alta)),
            'media_alta_vence': sum(a < b for a, b in zip(media_alta, so_alta)),
            'empates': sum(a == b for a, b in zip(media_alta, so_alta)),
            'vagas': (mean(efeito_vagas), sum(v > 0 for v in efeito_vagas), sum(v < 0 for v in efeito_vagas)),
            'pares': list(zip(media_alta, so_alta))}


def incerteza(semente=29, custo_fn=5, repeticoes=10000):
    """Intervalos para os números do teste: Wilson nas proporções, bootstrap por dia nos custos."""
    dados = fabricar(semente)
    treino = [l for l in dados if l[0] < 12]
    teste = [l for l in dados if l[0] >= 20]
    prob = riscos(treino)
    cortes = sorted(set(prob))
    regra = avaliar(teste, prob, cortes[1], custo_fn)
    por_dia = {}
    for dia in range(20, 30):
        pecas = [l for l in teste if l[0] == dia]
        r = avaliar(pecas, prob, cortes[1], custo_fn).custo
        alta = avaliar(pecas, prob, cortes[2], custo_fn).custo
        por_dia[dia] = (custo_fn * sum(l[2] for l in pecas) - r, alta - r)
    rng = Random(semente)
    economia, diferenca = [], []
    dias = list(por_dia)
    for _ in range(repeticoes):
        sorteio = [rng.choice(dias) for _ in dias]
        economia.append(sum(por_dia[d][0] for d in sorteio))
        diferenca.append(sum(por_dia[d][1] for d in sorteio))
    economia.sort()
    diferenca.sort()
    a, b = int(0.025 * repeticoes), int(0.975 * repeticoes) - 1
    return {'precisao': (regra.vp, regra.vp + regra.fp, wilson(regra.vp, regra.vp + regra.fp)),
            'recall': (regra.vp, regra.vp + regra.fn, wilson(regra.vp, regra.vp + regra.fn)),
            'por_dia': por_dia,
            'economia': (sum(v[0] for v in por_dia.values()), economia[a], economia[b]),
            'so_alta_menos_regra': (sum(v[1] for v in por_dia.values()), diferenca[a], diferenca[b])}


def binomial_bilateral(k, n):
    """Valor de p exato e bilateral para k em n, com probabilidade 1/2 em cada caso."""
    extremo = min(k, n - k)
    cauda = sum(comb(n, i) for i in range(extremo + 1)) / 2**n
    return min(1.0, 2 * cauda)


def casos(taxa=0.8, outra=0.6, tamanhos=(20, 50, 200)):
    """Quantos casos bastam para medir uma taxa de acerto, e para comparar duas."""
    print(f'Um prompt com {taxa:.0%} de acerto: intervalo de Wilson de 95%')
    print('casos | acertos | intervalo | largura em pontos')
    for n in tamanhos:
        k = round(taxa * n)
        lo, hi = wilson(k, n)
        print(f'{n} | {k} | {lo:.1%} a {hi:.1%} | {100 * (hi - lo):.1f}')
    necessarios = Z_95**2 * taxa * (1 - taxa) / 0.05**2
    print(f'Casos para ±5 pontos perto de {taxa:.0%}, pela aproximação normal:',
          ceil(necessarios))
    print(f'Dois prompts nos mesmos casos: A acerta {taxa:.0%}, B acerta {outra:.0%}')
    print('casos | só A acerta | só B acerta | valor de p exato')
    for n in tamanhos:
        so_b = round((1 - taxa) * n / 2)
        so_a = so_b + round((taxa - outra) * n)
        p = binomial_bilateral(so_b, so_a + so_b)
        print(f'{n} | {so_a} | {so_b} |', f'{p:.4f}' if p >= 1e-4 else '< 0.0001')


def imprimir_ampliado(ensaio, semente):
    if ensaio == 'bootstrap':
        r = bootstrap(semente=semente)
        print('Erro padrão da média por bootstrap:', round(r['ep_media'], 4), '| fórmula s/raiz(n):', round(stdev(ENERGIA) / sqrt(8), 4))
        print('Erro padrão da mediana por bootstrap:', round(r['ep_mediana'], 4))
        print('Intervalo percentil de 95% da média:', *r['ic_media'])
        print('Intervalo percentil de 95% da mediana:', *r['ic_mediana'])
        print('Medianas reamostradas e frequências:', sorted(r['medianas'].items()))
    elif ensaio == 'permutacao':
        observada, contagem, extremas, total = permutacao()
        print('Diferença observada:', observada)
        print('Diferenças possíveis e número de alocações:', sorted(contagem.items()))
        print(f'Alocações tão extremas quanto a observada: {extremas} de {total}; valor de p = {extremas / total:.2f}')
    elif ensaio == 'graus':
        base, escolhas, teste_medio, teste_escolhido = graus(semente)
        print('Grau | RMSE de treino | RMSE por cross-validation | RMSE de teste')
        for g, treino, cruzada, teste in base:
            print(f'{g} | {treino:.3f} | {cruzada:.3f} | {teste:.3f}')
        print('Em 200 coletas, grau escolhido pela cross-validation:', sorted(escolhas.items()))
        print('RMSE médio de teste por grau:', *(round(v, 3) for v in teste_medio))
        print('RMSE médio de teste do grau escolhido em cada coleta:', round(teste_escolhido, 3))
    elif ensaio == 'logistica':
        r = logistica(semente)
        print(f'Coeficientes ajustados: a = {r["a"]:.3f}, b = {r["b"]:.3f} | gerador: a = {A_REAL}, b = {B_REAL}')
        print('Loss logarítmica no treino ao longo da descida:', *(f'{k}:{v:.4f}' for k, v in r['trajetoria']))
        print('Riscos por faixa no treino:', *(round(p, 4) for p in r['por_faixa']), '| taxa do treino:', round(r['taxa_treino'], 4))
        print(f'Teste: {r["defeitos_teste"]} defeitos em {r["pecas_teste"]} peças')
        print('Previsor | loss logarítmica | Brier | AUC | custo com corte 1/6')
        for nome, (pl, br, ar, custo) in r['tabela'].items():
            print(f'{nome} | {pl:.4f} | {br:.4f} | {ar:.3f} | {custo}')
        print('Calibração da logística (risco médio previsto, defeitos, peças):',
              *(f'({p:.3f}, {k}, {n})' for p, k, n in r['calibracao']))
        print(f'Média em {r["fabricas"]} fábricas | loss logarítmica | Brier | AUC | custo com corte 1/6')
        for nome, (pl, br, ar, custo) in r['medias'].items():
            print(f'{nome} | {pl:.4f} | {br:.4f} | {ar:.3f} | {custo:.1f}')
        print(f'A logística tem loss menor que as faixas em {r["logistica_vence"]} das {r["fabricas"]} fábricas')
    elif ensaio == 'incerteza':
        r = incerteza(semente)
        for nome in ('precisao', 'recall'):
            k, n, (lo, hi) = r[nome]
            print(f'{nome}: {k}/{n} = {k / n:.3f}; Wilson de 95%: {lo:.3f} a {hi:.3f}')
        print('Por dia (economia diante de liberar tudo, custo de só alta menos custo da regra):', sorted(r['por_dia'].items()))
        print('Economia diante de liberar tudo: {} ; bootstrap por dia, 95%: {} a {}'.format(*r['economia']))
        print('Só alta menos a regra escolhida: {} ; bootstrap por dia, 95%: {} a {}'.format(*r['so_alta_menos_regra']))
    else:
        esperado = custo_esperado()
        print('Custo esperado por peça com os riscos do gerador:', *(f'{n} {v:.3f}' for n, v in esperado.items()))
        print('Em 240 peças:', *(f'{n} {240 * v:.1f}' for n, v in esperado.items()))
        r = estabilidade()
        print(f'{r["fabricas"]} fábricas simuladas. Regra escolhida na validação:', r['escolhas'])
        print('Custo no teste, média e desvio: média e alta {:.1f} ({:.1f}) | só alta {:.1f} ({:.1f})'.format(*r['media_alta'], *r['so_alta']))
        print(f'Média e alta custa menos em {r["media_alta_vence"]}; empata em {r["empates"]}')
        print('Efeito de oito vagas no custo (com limite menos sem): média {:.2f}; piora em {}; melhora em {}'.format(*r['vagas']))



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ensaio', choices=('sample', 'regression', 'alarms', 'bootstrap', 'permutation', 'degrees', 'logistic', 'uncertainty', 'stability', 'cases'),
                        nargs='?', default='alarms')
    parser.add_argument('--seed', dest='semente', type=int, help='17 para sample e regression, 29 para alarms por padrão')
    parser.add_argument('--n', type=int, default=20, help='peças por coleta no ensaio sample')
    parser.add_argument('--repeats', dest='repeticoes', type=int, default=4000, help='coletas ou retas simuladas')
    parser.add_argument('--fn-cost', dest='custo_fn', type=float, default=5, help='custo de liberar um defeito no ensaio alarms')
    parser.add_argument('--slots', dest='vagas', type=int, default=8, help='máximo de inspeções por dia em alarms (padrão: 8)')
    args = parser.parse_args()
    args.ensaio = {'sample': 'amostra', 'regression': 'regressao', 'alarms': 'alarmes', 'permutation': 'permutacao', 'degrees': 'graus',
                   'logistic': 'logistica', 'uncertainty': 'incerteza', 'stability': 'estabilidade', 'cases': 'casos'}.get(args.ensaio, args.ensaio)
    if args.vagas < 0:
        parser.error('Use zero ou mais vagas por dia.')
    if args.n < 1 or args.repeticoes < 2 or not isfinite(args.custo_fn) or args.custo_fn <= 0:
        parser.error('Use n positivo, ao menos duas repetições e custo positivo finito.')
    semente = args.semente
    if semente is None:
        semente = 29 if args.ensaio in ('alarmes', 'logistica', 'incerteza') else 17

    if args.ensaio == 'casos':
        casos()
    elif args.ensaio == 'amostra':
        histograma, intervalos = cobertura(args.n, 0.1, args.repeticoes, semente)
        print('Defeitos por amostra e frequências:', sorted(histograma.items()))
        print('Cobertura Wald e Wilson:', *(round(valor, 4) for valor in intervalos))
        print('Cobertura exata, somando a binomial:', *(round(valor, 4) for valor in cobertura_exata(args.n)))
    elif args.ensaio in ('bootstrap', 'permutacao', 'graus', 'logistica', 'incerteza', 'estabilidade'):
        imprimir_ampliado(args.ensaio, semente)
    elif args.ensaio == 'regressao':
        amostra = regressao(semente, args.repeticoes)
        print('Intercepto e inclinação dos cinco ciclos:', ajustar(X, Y))
        print('Média e desvio das inclinações simuladas:', round(mean(amostra), 4), round(stdev(amostra), 4))
        print('Desvio teórico:', round(2 / sqrt(10), 4))
    else:
        probabilidades, tabela, corte, original, alterado = simular_operacao(semente, args.custo_fn, args.vagas)
        print('Riscos por faixa:', *(round(p, 4) for p in probabilidades))
        print('Limiar, VP, FP, FN, VN, custo e Brier na validação')
        for limiar, linha in tabela:
            print(round(limiar, 4), *linha[:5], round(linha.brier, 4))
        print('Limiar escolhido:', round(corte, 4))
        for nome, cenario in [('Teste original', original), ('Teste alterado', alterado)]:
            linha = cenario.sem_limite
            print(nome, *linha[:5], round(linha.brier, 4))
            print('  Brier: risco constante do treino / risco por faixa:',
                  f'{cenario.brier_constante:.4f}', f'{linha.brier:.4f}')
            limitada = cenario.com_vagas
            print(f'  Com {args.vagas} vagas por dia: inspeções, VP, FP, FN, VN, custo:',
                  limitada.vp + limitada.fp, *limitada[:5])
        print('Dias e alarmes antes da limitação:', sorted(original.alarmes_por_dia.items()))
        print('Dias acima da capacidade:', sum(n > args.vagas for n in original.alarmes_por_dia.values()))


if __name__ == '__main__':
    main()
