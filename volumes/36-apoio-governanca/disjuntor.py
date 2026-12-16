"""Critérios de suspensão escritos antes de ligar, e um disjuntor que os aplica.

Uso: python3 disjuntor.py weeks     (a conferência de cada semana e o estado)
     python3 disjuntor.py backtest  (quatro versões do critério nas 12 semanas)
A conferência usa as encomendas sem sinal: nelas, o sinal não mudou nada, e o
atraso observado pode ser comparado com a média das probabilidades do modelo. Se
a média ficar fora do intervalo do observado, a semana dá alerta. Com alertas
seguidos, o disjuntor suspende a regra, e a feira volta à regra simples: ninguém
paga sinal.
Religar é decisão da dona do sistema, depois de entender a causa.
"""

import argparse
from statistics import mean

from comum import SEMANAS, VIRADA, semana, wilson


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


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('weeks', 'backtest'))
    {'weeks': modo_weeks, 'backtest': modo_backtest}[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
