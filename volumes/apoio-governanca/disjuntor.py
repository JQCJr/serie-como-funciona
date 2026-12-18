"""Critérios de suspensão escritos antes de ligar, e um disjuntor que os aplica.

Uso: python3 disjuntor.py weeks     (a conferência de cada semana e o estado)
     python3 disjuntor.py backtest  (quatro versões do critério nas 12 semanas)
     python3 disjuntor.py cost      (o que suspender custa, da semana seguinte à suspensão)
     python3 disjuntor.py blind     (uma mudança que a conferência não vê)
A conferência usa as encomendas sem sinal: nelas, o sinal não mudou nada, e o
atraso observado pode ser comparado com a média das probabilidades do modelo. Se
a média ficar fora do intervalo do observado, a semana dá alerta. Com alertas
seguidos, o disjuntor suspende a regra, e a feira volta à regra simples: ninguém
paga sinal.
Religar é decisão da dona do sistema, depois de entender a causa.
"""

import argparse
from statistics import mean

import comum
from comum import SEMANAS, VIRADA, semana, trocar, wilson


GRUPOS = {
    'todas': [lambda e: True],
    'por canal': [lambda e, s=s: e['site'] == s for s in (0, 1)],
    'oito grupos': [lambda e, s=s, t=t, p=p: (e['site'], e['tecnico'],
                                              e['paginas'] >= 300) == (s, t, p)
                    for s in (0, 1) for t in (0, 1) for p in (False, True)],
}


def conferencia(semanas, grupo=lambda e: True, z=1.96):
    """Atrasos observados e previstos nas encomendas sem sinal das semanas dadas."""
    sem = [e for n in semanas for e in semana(n) if not e['sinal'] and grupo(e)]
    if len(sem) < 5:                  # poucas encomendas não decidem nada
        return len(sem), 0.0, 0.0, 0.0, 1.0, False
    k = sum(e['atrasou'] for e in sem)
    previsto = mean(e['pontuacao'] for e in sem)
    lo, hi = wilson(k, len(sem), z)
    return len(sem), k / len(sem), previsto, lo, hi, not lo <= previsto <= hi


def disjuntor(janela=2, seguidos=2, grupos='todas', z=1.96):
    """Por semana: a conferência do primeiro grupo, se algum grupo deu alerta, e o
    estado da regra: ligada, alerta ou suspensa. Suspensa, só a dona religa."""
    estado, alertas, linhas = 'ligada', 0, []
    for n in range(1, SEMANAS + 1):
        semanas = range(max(1, n - janela + 1), n + 1)
        cs = [conferencia(semanas, g, z) for g in GRUPOS[grupos]]
        alerta = any(c[-1] for c in cs)
        if estado != 'suspensa':
            alertas = alertas + 1 if alerta else 0
            if alertas >= seguidos:
                estado = 'suspensa'
            else:
                estado = 'alerta' if alertas else 'ligada'
        linhas.append((n, cs[0], alerta, estado))
    return linhas


def modo_weeks():
    print('encomendas sem sinal | janela de 2 semanas | 2 alertas seguidos')
    print('sem | encomendas | atraso | IC 95% | previsto | estado')
    for n, (tam, obs, prev, lo, hi, _), _, estado in disjuntor():
        print(f'{n:2d} | {tam} | {obs:.3f} | {lo:.3f} a {hi:.3f} | '
              f'{prev:.3f} | {estado}')


def modo_backtest():
    print(f'o site muda de depósito na semana {VIRADA}')
    print('grupos | confiança | janela | alertas | alertas antes | suspende')
    criterios = (('todas', 1.96, 2, 2), ('por canal', 1.96, 1, 2),
                 ('oito grupos', 1.64, 1, 1), ('oito grupos', 1.96, 1, 2))
    for grupos, z, janela, seguidos in criterios:
        linhas = disjuntor(janela, seguidos, grupos, z)
        antes = sum(alerta for n, _, alerta, _ in linhas if n < VIRADA)
        quando = next((n for n, _, _, est in linhas if est == 'suspensa'), None)
        conf = {1.64: '90%', 1.96: '95%'}[z]
        print(f'{grupos} | {conf} | {janela} | {seguidos} | {antes} | '
              f'{"semana " + str(quando) if quando else "nunca"}')


def contar(semanas, estrategia):
    """Sinais, alarmes falsos e atrasos, com a regra ligada, suspensa ou
    suspensa só no site."""
    sinais = alarmes = atrasos = 0
    for e in (e for n in semanas for e in semana(n)):
        if estrategia == 'ligada':
            sinal = e['sinal']
        elif estrategia == 'suspensa':
            sinal = False
        else:
            sinal = e['sinal'] and not e['site']
        sinais += sinal
        alarmes += sinal and not e['atrasaria']
        atrasos += e['atrasou'] if sinal == e['sinal'] else e['atrasaria']
    return sinais, alarmes, atrasos


def modo_cost():
    # o atraso da semana só se conhece no fim dela: suspensa na semana n, a regra
    # simples vale da n + 1 em diante
    suspensa = next(n for n, _, _, est in disjuntor() if est == 'suspensa')
    semanas = range(suspensa + 1, SEMANAS + 1)
    n = sum(len(semana(k)) for k in semanas)
    print(f'semanas {semanas[0]} a {semanas[-1]} | {n} encomendas | suspensa no fim da '
          f'semana {suspensa}')
    print('estratégia | sinais | alarmes falsos | atrasos')
    for nome, estrategia in (('regra ligada', 'ligada'),
                             ('regra suspensa', 'suspensa'),
                             ('suspensa só no site', 'site')):
        s, al, at = contar(semanas, estrategia)
        print(f'{nome} | {s} | {al} | {at}')


def com_sinal(semanas, razao, z=1.96):
    """O critério 2: atraso de quem pagou sinal, contra o previsto vezes a razão
    entre atraso e previsto nas semanas de referência."""
    g = [e for n in semanas for e in semana(n) if e['sinal']]
    k = sum(e['atrasou'] for e in g)
    previsto = razao * mean(e['pontuacao'] for e in g)
    lo, hi = wilson(k, len(g), z)
    return not lo <= previsto <= hi


def criterio2(referencia, janela=2, seguidos=2):
    """Por semana: alerta do critério 2 e estado da regra."""
    ref = [e for n in referencia for e in semana(n) if e['sinal']]
    razao = sum(e['atrasou'] for e in ref) / sum(e['pontuacao'] for e in ref)
    estado, alertas, linhas = 'ligada', 0, []
    for n in range(1, SEMANAS + 1):
        alerta = com_sinal(range(max(1, n - janela + 1), n + 1), razao)
        if estado != 'suspensa':
            alertas = alertas + 1 if alerta else 0
            estado = ('suspensa' if alertas >= seguidos
                      else 'alerta' if alertas else 'ligada')
        linhas.append((n, None, alerta, estado))
    return linhas


def balanco(linhas):
    """Alertas antes da mudança e a semana em que a regra foi suspensa."""
    antes = sum(alerta for n, _, alerta, _ in linhas if n < VIRADA)
    quando = next((n for n, _, _, est in linhas if est == 'suspensa'), None)
    return antes, f'semana {quando}' if quando else 'nunca'


def modo_blind():
    print('a mudança da semana 8 atinge só as de risco, as que pagam sinal')
    with trocar(comum, DERIVA_EM='risco'):
        risco = [e for e in comum.todas() if e['pontuacao'] >= comum.LIMIAR]
        for nome, sel in (('antes', lambda n: n < VIRADA),
                          ('depois', lambda n: n >= VIRADA)):
            g = [e for e in risco if sel(e['semana'])]
            taxa = sum(e['atrasaria'] for e in g) / len(g)
            print(f'atraso sem sinal das de risco, {nome} da 8, '
                  f'só na simulação: {taxa:.3f}')
        print('critério | olha para | alertas antes da 8 | suspende')
        criterios = (('1, o da conferência semanal', 'sem sinal', disjuntor()),
            ('2, referência 1 a 4', 'com sinal', criterio2(range(1, 5))),
            ('2, referência 1 a 7', 'com sinal', criterio2(range(1, 8))))
        for nome, olha, linhas in criterios:
            antes, quando = balanco(linhas)
            print(f'{nome} | {olha} | {antes} | {quando}')
    antes, quando = balanco(criterio2(range(1, 5)))
    print('2, referência 1 a 4, a mudança no site | com sinal | '
          f'{antes} | {quando}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('weeks', 'backtest', 'cost', 'blind'))
    modos = {'weeks': modo_weeks, 'backtest': modo_backtest, 'cost': modo_cost,
             'blind': modo_blind}
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
