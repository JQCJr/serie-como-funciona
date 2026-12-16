"""Quanto os resultados dependem das hipóteses da simulação.

Uso: python3 sensibilidade.py review   (o acerto do revisor e a faixa de revisão)
     python3 sensibilidade.py effect   (o efeito do sinal e o que o controle mede)
     python3 sensibilidade.py drift    (o tamanho da mudança e o disjuntor)
     python3 sensibilidade.py appeal   (a chance de contestar e o que se corrige)
Cada modo troca um valor de comum.py, revisao.py ou efeitos.py, roda de novo o
mesmo cálculo e devolve o valor original. As sementes não mudam: a diferença
entre as linhas vem só do valor trocado.
"""

import argparse

import comum
import disjuntor
import efeitos
import revisao
from comum import trocar


def modo_review():
    print('faixa 0.4 a 0.6 | sem revisão: 19 alarmes falsos, '
          '100 atrasos sem sinal')
    print('acerto do revisor | alarmes falsos | atrasos sem sinal')
    for acerto in (0.5, 0.6, 0.7, 0.85, 0.95):
        with trocar(revisao, ACERTO_REVISOR=acerto):
            _, al, pe, _, _ = revisao.medir((0.4, 0.6))
        marca = '  <- o do volume' if acerto == 0.85 else ''
        print(f'{acerto:.2f} | {al} | {pe}{marca}')


def efeito_medido():
    """O multiplicador medido pelo controle, com o intervalo do controle."""
    alto = [e for e in comum.todas() if e['pontuacao'] >= comum.LIMIAR]
    com = [e for e in alto if e['sinal']]
    ctl = [e for e in alto if e['controle']]
    k1 = sum(e['atrasou'] for e in com) / len(com)
    k0 = sum(e['atrasou'] for e in ctl)
    lo, hi = comum.wilson(k0, len(ctl))
    return k1, k0, len(ctl), k1 / (k0 / len(ctl)), k1 / hi, k1 / lo


def modo_effect():
    print('efeito verdadeiro | com sinal | controle | medido | faixa pelo controle')
    for efeito in (1.0, 0.8, 0.6, 0.4):
        with trocar(comum, EFEITO_SINAL=efeito):
            k1, k0, n0, med, a, b = efeito_medido()
        print(f'{efeito:.1f} | {k1:.3f} | {k0}/{n0} | {med:.2f} | '
              f'{a:.2f} a {b:.2f}')


def suspende(*criterio):
    """A semana em que o disjuntor suspende, ou 'nunca'."""
    linhas = disjuntor.disjuntor(*criterio)
    quando = next((n for n, _, _, est in linhas if est == 'suspensa'), None)
    return f'semana {quando}' if quando else 'nunca'


def modo_drift():
    print('soma ao z do site | atraso do site, semanas 8 a 12 | '
          'suspende, todas | suspende, por canal')
    for deriva in (0.0, 0.4, 0.8, 1.2, 1.6, 2.4):
        with trocar(comum, DERIVA=deriva):
            site = [e for n in range(comum.VIRADA, comum.SEMANAS + 1)
                    for e in comum.semana(n) if e['site'] and not e['sinal']]
            taxa = sum(e['atrasou'] for e in site) / len(site)
            todas, canal = suspende(), suspende(1, 2, 'por canal')
        print(f'{deriva:.1f} | {taxa:.3f} | {todas} | {canal}')


def modo_appeal():
    print('chance de contestar um sinal indevido | contestações | '
          'indevidos devolvidos, de 32')
    for chance in (0.1, 0.2, 0.4, 0.6, 0.8):
        contestacoes = devolvidos = 0
        with trocar(efeitos, CONTESTA_INDEVIDO=chance):
            for linha in efeitos.contestacoes().values():
                contestacoes += linha[0]
                devolvidos += linha[2]
        print(f'{chance:.1f} | {contestacoes} | {devolvidos}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('review', 'effect', 'drift', 'appeal'))
    modos = {'review': modo_review, 'effect': modo_effect, 'drift': modo_drift,
             'appeal': modo_appeal}
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
