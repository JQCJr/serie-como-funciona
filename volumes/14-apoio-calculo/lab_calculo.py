"""Laboratório do guia Cálculo para machine learning (Série Como funciona, volume 14).

Doze comandos, um por experimento. Python 3.8 ou posterior, só biblioteca padrão.
Liste-os com: python3 lab_calculo.py --help
"""
import argparse
from math import exp, isclose, isfinite, log, sqrt
from statistics import mean
import random

TREINO = (0., 1., 2., 3., 4.)
VALIDACAO = (.5, 1.5, 2.5, 3.5)
TESTE = tuple(.25 + .5*i for i in range(8))
INICIAL = (0., 4., 1., .25)  # b, w, v, c


def energia(t):
    return 2 + 3*t + .5*t*t


def central(f, x, h):
    return (f(x+h) - f(x-h)) / (2*h)


def trapezios(f, a, b, n):
    passo = (b-a)/n
    return passo * ((f(a)+f(b))/2 + sum(f(a+j*passo) for j in range(1,n)))


def perda_reta(w, b):
    return mean(.5*(w*x+b-2*x)**2 for x in (-1,0,1))


def descida(taxa, passos):
    w, b = 0., 1.
    yield 0, w, b, perda_reta(w,b)
    for k in range(1, passos+1):
        dw, db = 2*(w-2)/3, b
        w, b = w-taxa*dw, b-taxa*db
        yield k, w, b, perda_reta(w,b)


def prever(parametros, t):
    b, w, v, c = parametros
    x = t-2
    return 10 + b + w*x + v*max(0., x-c)


def perda_gradiente(parametros, tempos):
    b, w, v, c = parametros
    soma = 0.
    grad = [0.]*4
    for t in tempos:
        x = t-2
        h = max(0., x-c)
        erro = prever(parametros,t)-energia(t)
        soma += .5*erro*erro
        # Em x=c adotamos derivada zero para a ReLU.
        locais = (1., x, h, -v if x>c else 0.)
        for j, derivada in enumerate(locais):
            grad[j] += erro*derivada
    return soma/len(tempos), tuple(s/len(tempos) for s in grad)


def checar(parametros, tempos, h=1e-5):
    """Cada perturbação parte da mesma cópia dos weights."""
    _, analitico = perda_gradiente(parametros,tempos)
    numerico = []
    for j in range(len(parametros)):
        def com_peso(valor):
            copia = list(parametros)
            copia[j] = valor
            return mean(.5*(prever(copia,t)-energia(t))**2 for t in tempos)
        numerico.append(central(com_peso,parametros[j],h))
    return analitico, tuple(numerico)


def treinar(taxa, passos):
    parametros = INICIAL
    for _ in range(passos):
        _, grad = perda_gradiente(parametros,TREINO)
        parametros = tuple(p-taxa*g for p,g in zip(parametros,grad))
        if not all(isfinite(p) for p in parametros):
            raise ValueError('A trajetória divergiu. Reduza a taxa ou o número de passos.')
    return parametros


def reta_referencia(tempos):
    """Ajusta a reta aos mesmos exemplos e a expressa nos parâmetros do projeto."""
    xs = [t-2 for t in tempos]
    ys = [energia(t) for t in tempos]
    media_x, media_y = mean(xs), mean(ys)
    soma_xx = sum((x-media_x)**2 for x in xs)
    soma_xy = sum((x-media_x)*(y-media_y) for x,y in zip(xs,ys))
    w = soma_xy / soma_xx
    b = media_y - w*media_x - 10
    return b, w, 0., .25


def ajustar_parabola(tempos, leituras):
    """Ajusta a + b*t + c*t² por mínimos quadrados a todos os pares fornecidos."""
    if len(tempos) != len(leituras) or len(set(tempos)) < 3:
        raise ValueError('Use uma leitura por tempo e pelo menos três tempos distintos.')

    media_t = mean(tempos)
    media_t2 = mean(t*t for t in tempos)
    media_y = mean(leituras)
    # Centralizar as duas colunas elimina o intercepto do sistema para b e c.
    x = [t - media_t for t in tempos]
    z = [t*t - media_t2 for t in tempos]
    y = [leitura - media_y for leitura in leituras]
    xx = sum(v*v for v in x)
    zz = sum(v*v for v in z)
    xz = sum(u*v for u, v in zip(x, z))
    xy = sum(u*v for u, v in zip(x, y))
    zy = sum(u*v for u, v in zip(z, y))
    determinante = xx*zz - xz*xz
    if determinante <= 0:
        raise ValueError('As escalas das colunas impedem resolver o ajuste nesta precisão.')
    b = (xy*zz - zy*xz) / determinante
    c = (xx*zy - xz*xy) / determinante
    a = media_y - b*media_t - c*media_t2
    return a, b, c


def prever_parabola(coeficientes, t):
    a, b, c = coeficientes
    return a + t*(b + c*t)


def metricas_dos_erros(erros):
    return mean(abs(e) for e in erros), sqrt(mean(e*e for e in erros))


def metricas(parametros, tempos):
    erros = [prever(parametros,t)-energia(t) for t in tempos]
    return metricas_dos_erros(erros)


def taxa_da_rede(parametros, t):
    """Derivada em Wh/min. Na quina, os dois limites laterais são diferentes."""
    _, w, v, c = parametros
    x = t - 2
    if v == 0 or x < c:
        return w
    if x > c:
        return w + v
    return None


def mae_potencia(inclinacao, tempos):
    erros = []
    for t in tempos:
        taxa = inclinacao(t)
        if taxa is None:
            return None
        erros.append(abs(60 * (taxa - (3 + t))))
    return mean(erros)


def softmax(escores):
    maior = max(escores)
    termos = [exp(s-maior) for s in escores]
    soma = sum(termos)
    return tuple(termo/soma for termo in termos)


def probabilidades_do_lote(lote):
    """Cada linha corresponde a uma observação e as colunas são suas classes."""
    return tuple(softmax(linha) for linha in lote)


def testar_softmax():
    """Teste da página 109: alterar uma linha e comparar as duas observações."""
    a = (log(2), 0., 0.)
    b = (0., 0., log(2))
    antes = probabilidades_do_lote((a, b))
    depois = probabilidades_do_lote((tuple(s+10 for s in a), b))
    for nome, p, q in zip(('A', 'B'), antes, depois):
        print(f'{nome}: antes={p}, depois={tuple(round(v, 10) for v in q)}, soma={sum(q):.10f}')
        if not (isclose(sum(p), 1.) and isclose(sum(q), 1.)
                and all(isclose(x, y, abs_tol=1e-12) for x, y in zip(p, q))):
            raise ArithmeticError('Revise a normalização das classes dentro de cada linha.')


def projeto(passos=80):
    candidatos = []
    for taxa in (.02, .08, .20):
        p = treinar(taxa,passos)
        candidatos.append((taxa, p, metricas(p,VALIDACAO)[0]))
    melhor = min(candidatos, key=lambda c:(c[2],c[0]))
    return candidatos, melhor


def curva():
    print('h | derivada à frente | derivada central em t=2')
    for h in (1., .1, .01, 1e-5, 1e-12, 1e-16):
        print(f'{h:g} | {(energia(2+h)-energia(2))/h:.9f} | {central(energia,2.,h):.9f}')
    print('Integral de t² de 0 a 2; valor exato 8/3')
    for n in (2,4,8,16):
        print(f'{n} trapézios: {trapezios(lambda t:t*t,0.,2.,n):.8f}')
    print('Diferença à frente com sensor de ±0,01 Wh: limites em Wh/min')
    print('h (min) | bias | limite do sensor | limite do erro total')
    for h in (.01, .1, .2):
        vies = h / 2
        sensor = .02 / h
        print(f'{h:.2f} | {vies:.3f} | {sensor:.3f} | {vies + sensor:.3f}')


# ---------------------------------------------------------------- projeto ampliado
# Acrescentado na edição ampliada. Tudo o que está acima reproduz as contas feitas à mão no guia.
TESTE_POTENCIA = (.3, .7, 1.2, 1.6, 2.3, 2.9, 3.4, 3.8)      # tempos sem simetria em torno dos trechos


def energia_quina(t):
    """Segundo ensaio: o motor muda de regime aos 2,5 min e a taxa passa de 3 para 6 Wh/min."""
    return 2 + 3*t if t <= 2.5 else 9.5 + 6*(t-2.5)


def taxa_quina(t):
    return 3. if t < 2.5 else 6.


def perda_grad(parametros, tempos, curva):
    b, w, v, c = parametros
    soma, grad = 0., [0.]*4
    for t in tempos:
        x = t-2
        h = max(0., x-c)
        erro = prever(parametros, t) - curva(t)
        soma += .5*erro*erro
        for j, d in enumerate((1., x, h, -v if x > c else 0.)):
            grad[j] += erro*d
    return soma/len(tempos), tuple(g/len(tempos) for g in grad)


def mae(previsao, tempos, curva):
    return mean(abs(previsao(t) - curva(t)) for t in tempos)


def trajetoria(taxa, passos, curva=energia):
    """Treina e guarda, a cada passo, a loss de treino e o MAE de validação."""
    p, linhas = INICIAL, []
    for k in range(passos+1):
        perda, grad = perda_grad(p, TREINO, curva)
        linhas.append((k, perda, mae(lambda t: prever(p, t), VALIDACAO, curva), p))
        p = tuple(a - taxa*g for a, g in zip(p, grad))
    return linhas


def reta_minimos_quadrados(tempos, leituras):
    mt, my = mean(tempos), mean(leituras)
    m = sum((t-mt)*(y-my) for t, y in zip(tempos, leituras)) / sum((t-mt)**2 for t in tempos)
    return my - m*mt, m


def mae_taxa(inclinacao, tempos, taxa_real):
    return mean(abs(60*(inclinacao(t) - taxa_real(t))) for t in tempos)


def avaliar(curva, taxa_real, rede):
    a0, m = reta_minimos_quadrados(TREINO, [curva(t) for t in TREINO])
    coef = ajustar_parabola(TREINO, [curva(t) for t in TREINO])
    modelos = {'reta': (lambda t: a0 + m*t, lambda t: m),
               'rede': (lambda t: prever(rede, t), lambda t: taxa_da_rede(rede, t)),
               'parabola': (lambda t: prever_parabola(coef, t), lambda t: coef[1] + 2*coef[2]*t)}
    saida = {}
    for nome, (f, df) in modelos.items():
        saida[nome] = {'mae_validacao': mae(f, VALIDACAO, curva), 'mae_teste': mae(f, TESTE, curva),
                       'potencia_teste_simetrico': mae_taxa(df, TESTE, taxa_real),
                       'potencia_teste_novo': mae_taxa(df, TESTE_POTENCIA, taxa_real)}
    return saida, coef, (a0, m)


def projeto_ampliado(passos=2000):
    r = {'passos': passos, 'taxas': {}}
    for taxa in (.05, .2, .4, .5):
        tr = trajetoria(taxa, passos)
        melhor = min(tr, key=lambda l: (l[2], l[0]))
        r['taxas'][str(taxa)] = {
            'curva': [(k, round(perda, 6), round(val, 6)) for k, perda, val, _ in tr if k <= 400],
            'passo_80': {'perda_treino': tr[80][1], 'mae_validacao': tr[80][2], 'pesos': tr[80][3]},
            'melhor_validacao': {'passo': melhor[0], 'perda_treino': melhor[1], 'mae_validacao': melhor[2], 'pesos': melhor[3]},
            'final': {'perda_treino': tr[-1][1], 'mae_validacao': tr[-1][2], 'pesos': tr[-1][3]}}
    t02 = r['taxas']['0.2']
    r['parada_antecipada'], _, _ = avaliar(energia, lambda t: 3+t, t02['melhor_validacao']['pesos'])
    r['convergida'], coef, reta = avaliar(energia, lambda t: 3+t, t02['final']['pesos'])
    r['parabola_coeficientes'], r['reta'] = coef, reta
    # potência não discrimina no teste simétrico: duas redes diferentes, o mesmo resultado
    r['potencia_duas_redes'] = {nome: {'simetrico': mae_taxa(lambda t: taxa_da_rede(p, t), TESTE, lambda t: 3+t),
                                       'novo': mae_taxa(lambda t: taxa_da_rede(p, t), TESTE_POTENCIA, lambda t: 3+t)}
                                for nome, p in (('passo 80', t02['passo_80']['pesos']), ('convergida', t02['final']['pesos']))}
    # segundo ensaio: a curva tem uma quina de verdade
    tr2 = trajetoria(.2, passos, energia_quina)
    r['quina'] = {'pesos': tr2[-1][3], 'perda_treino': tr2[-1][1], 'passos_ate_perda_1e-6': next((k for k, perda, _, _ in tr2 if perda < 1e-6), None)}
    r['quina']['modelos'], coef2, reta2 = avaliar(energia_quina, taxa_quina, tr2[-1][3])
    r['quina']['parabola_coeficientes'], r['quina']['reta'] = coef2, reta2
    r['quina']['curva'] = [(k, round(perda, 6), round(val, 6)) for k, perda, val, _ in tr2 if k <= 400]
    return r


def imprimir_projeto(r):
    print('Projeto ampliado · rede treinada com mais passos')
    print('taxa | MAE de validação no passo 80 | menor MAE de validação (passo) | MAE de validação no fim | loss de treino no fim')
    for taxa, d in r['taxas'].items():
        print(f"{taxa} | {d['passo_80']['mae_validacao']:.6f} | {d['melhor_validacao']['mae_validacao']:.6f} ({d['melhor_validacao']['passo']}) | "
              f"{d['final']['mae_validacao']:.6f} | {d['final']['perda_treino']:.6f}")
    print('Weights no fim, taxa 0,2:', tuple(round(v, 6) for v in r['taxas']['0.2']['final']['pesos']))
    for nome in ('parada_antecipada', 'convergida'):
        print(nome, '| modelo | MAE validação | MAE teste | potência, teste simétrico (W) | potência, teste novo (W)')
        for m, d in r[nome].items():
            print(f"  {m} | {d['mae_validacao']:.6f} | {d['mae_teste']:.6f} | {d['potencia_teste_simetrico']:.3f} | {d['potencia_teste_novo']:.3f}")
    print('Potência de duas redes diferentes:', r['potencia_duas_redes'])
    q = r['quina']
    print('Segundo ensaio · curva com mudança de regime aos 2,5 min')
    print('  weights da rede:', tuple(round(v, 6) for v in q['pesos']), '| loss de treino', f"{q['perda_treino']:.2e}", '| passos até loss < 1e-6:', q['passos_ate_perda_1e-6'])
    for m, d in q['modelos'].items():
        print(f"  {m} | {d['mae_validacao']:.6f} | {d['mae_teste']:.6f} | {d['potencia_teste_simetrico']:.3f} | {d['potencia_teste_novo']:.3f}")


def ensaio_com_ruido(amplitude, sementes=range(1, 21), passos=2000, taxa=.2):
    """Repete os dois ensaios com erro uniforme de até `amplitude` Wh nas leituras de treino e validação.
    O teste continua comparando com a curva geradora, sem ruído."""
    import random
    saida = {}
    for nome_curva, curva in (('suave', energia), ('quina', energia_quina)):
        linhas = []
        for semente in sementes:
            rng = random.Random(semente)
            lido = {t: curva(t) + rng.uniform(-amplitude, amplitude) for t in TREINO + VALIDACAO}
            medido = lambda t: lido[t]
            y = [lido[t] for t in TREINO]
            a0, m = reta_minimos_quadrados(TREINO, y)
            coef = ajustar_parabola(TREINO, y)
            p, melhor = INICIAL, None
            for k in range(passos + 1):
                val = mae(lambda t: prever(p, t), VALIDACAO, medido)
                if melhor is None or val < melhor[1]:
                    melhor = (k, val, p)
                _, grad = perda_grad(p, TREINO, medido)
                p = tuple(a - taxa*g for a, g in zip(p, grad))
            modelos = {'reta': lambda t: a0 + m*t, 'parabola': lambda t: prever_parabola(coef, t),
                       'rede_parada': lambda t: prever(melhor[2], t), 'rede_final': lambda t: prever(p, t)}
            val = {n: mae(f, VALIDACAO, medido) for n, f in modelos.items()}
            tes = {n: mae(f, TESTE, curva) for n, f in modelos.items()}
            candidatos = ('reta', 'parabola', 'rede_parada')
            linhas.append({'semente': semente, 'passo_parada': melhor[0], 'validacao': val, 'teste': tes,
                           'escolhido': min(candidatos, key=lambda n: val[n]),
                           'melhor_no_teste': min(candidatos, key=lambda n: tes[n])})
        passos_parada = sorted(l['passo_parada'] for l in linhas)
        saida[nome_curva] = {
            'teste_medio': {n: mean(l['teste'][n] for l in linhas) for n in linhas[0]['teste']},
            'escolhas': {n: sum(l['escolhido'] == n for l in linhas) for n in ('reta', 'parabola', 'rede_parada')},
            'escolha_certa': sum(l['escolhido'] == l['melhor_no_teste'] for l in linhas),
            'parada_melhor_que_final': sum(l['teste']['rede_parada'] < l['teste']['rede_final'] for l in linhas),
            'passo_parada': {'menor': passos_parada[0], 'mediana': passos_parada[len(passos_parada)//2], 'maior': passos_parada[-1]},
            'sorteios': len(linhas)}
    return saida


def imprimir_ruido(r):
    for amplitude, por_curva in r.items():
        for nome, d in por_curva.items():
            print(f'Ruído de até {amplitude} Wh, curva {nome}, {d["sorteios"]} sorteios')
            print('  MAE médio no teste (Wh): ' + ' | '.join(f'{n} {v:.4f}' for n, v in d['teste_medio'].items()))
            print(f'  escolhas da validação: {d["escolhas"]}; coincidiram com o melhor no teste em {d["escolha_certa"]}')
            print(f'  passo de parada: {d["passo_parada"]}; rede parada melhor que a final em {d["parada_melhor_que_final"]}')




def montecarlo(semente=1):
    """Integral de x² entre 0 e 1 por média de alturas sorteadas."""
    pontos = (.1, .3, .6, .8)
    print('Quatro pontos do guia: média das alturas =', f'{mean(x*x for x in pontos):.3f}')
    print('Valor exato da integral: 0.333333')
    print('n | uma estimativa | erro típico | 0,298/raiz(n)')
    gerador = random.Random(semente)
    for n in (100, 400, 1600, 6400):
        estimativas = [mean(gerador.random()**2 for _ in range(n)) for _ in range(200)]
        tipico = sqrt(mean((e - 1/3)**2 for e in estimativas))
        print(f'{n} | {estimativas[0]:.6f} | {tipico:.6f} | {sqrt(4/45)/sqrt(n):.6f}')

def taylor():
    """Tangente e termo de curvatura na curva de energia e em um cubo."""
    print('Energia em torno de t = 2: E(2+h) = 10 + 5h + h²/2')
    print('h | tangente | curvatura | soma | exato')
    for h in (.1, .2, .4, .8):
        print(f'{h} | {10 + 5*h:.4f} | {h*h/2:.4f} | {10 + 5*h + h*h/2:.4f} | {energia(2 + h):.4f}')
    print('Cubo em x = 2: tangente 8 + 12h, curvatura 6h²')
    print('h | erro da tangente | erro com a curvatura')
    for h in (.1, .2, .4, .8):
        exato = (2 + h)**3
        print(f'{h} | {exato - (8 + 12*h):.4f} | {exato - (8 + 12*h + 6*h*h):.4f}')


def vale(taxa=.1, passos=5, beta=0.):
    """Descida em Q = (a² + 16b²)/2 a partir de (1, 1); beta > 0 liga a média móvel."""
    a, b, ma, mb = 1., 1., 0., 0.
    linhas = [(0, a, b, (a*a + 16*b*b)/2)]
    for k in range(1, passos + 1):
        ga, gb = a, 16*b
        if beta:
            ma, mb = beta*ma + (1 - beta)*ga, beta*mb + (1 - beta)*gb
            ga, gb = ma, mb
        a, b = a - taxa*ga, b - taxa*gb
        linhas.append((k, a, b, (a*a + 16*b*b)/2))
    return linhas


def momentum():
    """A média móvel da página do momentum e seu efeito no vale estreito."""
    m = 0.
    print('Rodada | gradiente | média m = 0,8 m + 0,2 g')
    for k, g in enumerate((4, -2, 4), 1):
        m = .8*m + .2*g
        print(f'{k} | {g} | {m:.3f}')
    print('Vale estreito, taxa 0,1, depois de 40 passos')
    print('média | a | b | Q')
    for nome, beta in (('sem', 0.), ('beta 0,8', .8)):
        k, a, b, q = vale(.1, 40, beta)[-1]
        print(f'{nome} | {a:.6f} | {b:.6f} | {q:.8f}')
    trocas = lambda beta: sum(1 for x, y in zip(vale(.1, 10, beta), vale(.1, 10, beta)[1:]) if x[2]*y[2] < 0)
    print(f'Trocas de sinal de b em 10 passos: sem média {trocas(0.)}, com média {trocas(.8)}')


def newton():
    """Passo de Newton em duas escalas e iterações em uma loss não quadrática."""
    a, b = 1., 2.
    d = (-(4*a)/4, -b/1)
    print(f'J = (4a² + b²)/2 em (1, 2): gradiente = ({4*a:g}, {b:g})')
    print(f'Passo de Newton d = ({d[0]:g}, {d[1]:g}), novo ponto = ({a + d[0]:g}, {b + d[1]:g})')
    print(f'Descida com taxa 0,2: novo ponto = ({a - .2*4*a:g}, {b - .2*b:g})')
    print('J = w⁴/4 − w, mínimo em w = 1, a partir de w = 2')
    w = 2.
    for k in range(5):
        print(f'{k} | w = {w:.8f} | J′ = {w**3 - 1:.8f}')
        w = w - (w**3 - 1)/(3*w*w)


def gradiente():
    """Erro da diferença central para x³ em x = 2, onde a derivada é 12."""
    print('h | diferença central | erro absoluto | h² (truncamento)')
    for expoente in (1, 2, 3, 4, 5, 6, 8, 10, 12):
        h = 10.**-expoente
        d = central(lambda x: x**3, 2., h)
        print(f'1e-{expoente:02d} | {d:.10f} | {abs(d - 12):.2e} | {h*h:.0e}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='ensaio',required=True)
    sub.add_parser('curve', help='taxas à frente e central em t = 2, trapézios e erro do sensor')
    sub.add_parser('montecarlo', help='integral de x² por média de alturas sorteadas')
    sub.add_parser('taylor', help='tangente, curvatura e resto em duas funções')
    v = sub.add_parser('valley', help='descida em um vale estreito')
    v.add_argument('--rate', dest='taxa', type=float, default=.1)
    v.add_argument('--steps', dest='passos', type=int, default=5)
    sub.add_parser('momentum', help='média móvel de gradientes e seu efeito no vale')
    sub.add_parser('newton', help='passo de Newton em duas escalas e em uma loss não quadrática')
    sub.add_parser('gradient', help='escolha de h na checagem por diferença central')
    sub.add_parser('softmax', help='teste do eixo das classes da página 109')
    d = sub.add_parser('descent', help='gradient descent na reta de três pontos')
    d.add_argument('--rate', dest='taxa',type=float,default=.75)
    d.add_argument('--steps', dest='passos',type=int,default=6)
    sub.add_parser('project', help='treino até a convergência, parada antecipada e segundo ensaio')
    sub.add_parser('noise', help='repete os dois ensaios com erro nas leituras, em vinte sorteios')
    r = sub.add_parser('network', help='gradiente inicial, escolha de taxa, validação e teste da rede pequena')
    r.add_argument('--steps', dest='passos',type=int,default=80)
    r.add_argument('--test', dest='teste', choices=('reta', 'rede', 'parabola'),
                   help='informe o modelo escolhido na validação para abrir o teste')
    args = parser.parse_args()
    if getattr(args,'passos',0)<0:
        parser.error('Use zero ou mais passos.')
    if args.ensaio=='curve':
        curva()
    elif args.ensaio=='montecarlo':
        montecarlo()
    elif args.ensaio=='taylor':
        taylor()
    elif args.ensaio=='valley':
        print('Passo | a | b | Q')
        for k, a, b, q in vale(args.taxa, args.passos):
            print(f'{k} | {a:.6f} | {b:.6f} | {q:.6f}')
    elif args.ensaio=='momentum':
        momentum()
    elif args.ensaio=='newton':
        newton()
    elif args.ensaio=='gradient':
        gradiente()
    elif args.ensaio=='softmax':
        testar_softmax()
    elif args.ensaio=='project':
        import json
        r = projeto_ampliado()
        r['ruido'] = {str(a): ensaio_com_ruido(a) for a in (.01, .05, .2)}
        imprimir_projeto(r)
        json.dump(r, open('lab_calculo.json', 'w'), ensure_ascii=False, indent=1)
    elif args.ensaio=='noise':
        imprimir_ruido({str(a): ensaio_com_ruido(a) for a in (.01, .05, .2)})
    elif args.ensaio=='descent':
        if not isfinite(args.taxa) or args.taxa<=0:
            parser.error('Use uma taxa positiva e finita.')
        print('Passo | w | b | metade do erro quadrático médio')
        try:
            for k,w,b,j in descida(args.taxa,args.passos):
                print(f'{k} | {w:.8f} | {b:.8f} | {j:.8f}')
                if not isfinite(j):
                    parser.exit(1,'A loss divergiu. Reduza a taxa.\n')
        except OverflowError:
            parser.exit(1,'A loss divergiu. Reduza a taxa.\n')
    else:
        analitico, numerico = checar(INICIAL,TREINO)
        print('Derivadas iniciais em b, w, v e c')
        for nome,a,n in zip('bwvc',analitico,numerico):
            print(f'{nome}: analítica={a:.8f}, central={n:.8f}, diferença={abs(a-n):.2e}')
        candidatos, (taxa,p,_) = projeto(args.passos)
        for eta,_,mae in candidatos:
            print(f'Taxa {eta:.2f}, MAE na validação {mae:.6f} Wh')
        print('Taxa escolhida:',taxa,'Weights:',tuple(round(v,6) for v in p))
        reta = reta_referencia(TREINO)
        coeficientes = ajustar_parabola(TREINO, [energia(t) for t in TREINO])
        print('Parábola ajustada, coeficientes (a, b, c):', coeficientes)
        modelos = {
            'reta': (lambda t: prever(reta, t), lambda t: reta[1]),
            'rede': (lambda t: prever(p, t), lambda t: taxa_da_rede(p, t)),
            'parabola': (lambda t: prever_parabola(coeficientes, t),
                         lambda t: coeficientes[1] + 2 * coeficientes[2] * t),
        }
        print('Validação nos quatro tempos | MAE de energia (Wh)')
        for nome, (previsao, _) in modelos.items():
            erros = [previsao(t) - energia(t) for t in VALIDACAO]
            mae, _ = metricas_dos_erros(erros)
            print(f'{nome} | {mae:.6f}')
        if args.teste is None:
            print('Anote o modelo com menor MAE e o valor. Para abrir o teste, '
                  'repita o comando acrescentando --test e o nome anotado.')
            return

        print('Modelo registrado antes do teste:', args.teste)
        print('Teste nos oito tempos | MAE de energia (Wh) | RMSE de energia (Wh) '
              '| MAE de potência (W) | atende a MAE < 20 W?')
        for nome, (previsao, inclinacao) in modelos.items():
            erros = [previsao(t) - energia(t) for t in TESTE]
            mae, rmse = metricas_dos_erros(erros)
            potencia = mae_potencia(inclinacao, TESTE)
            if potencia is None:
                resultado = 'indefinido na quina | sem avaliação'
            else:
                atende = 'sim' if potencia < 20 else 'não'
                resultado = f'{potencia:.3f} | {atende}'
            print(f'{nome} | {mae:.6f} | {rmse:.6f} | {resultado}')


if __name__=='__main__':
    main()
