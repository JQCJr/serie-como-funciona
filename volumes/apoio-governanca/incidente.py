"""O registro de um incidente: severidade, linha do tempo, afetados e ações.

Uso: python3 incidente.py
Monta, do disjuntor e das semanas, o registro do incidente do site. A severidade
segue a escala escrita antes de ligar, SEVERIDADE; causa e ações vêm depois.
"""

from comum import SEMANAS, VIRADA, semana
from disjuntor import disjuntor

SEVERIDADE = (
    ('grave', 'dano irreversível, ou a direitos; relatar para fora'),
    ('média', 'regra suspensa; dano reversível a clientes'),
    ('baixa', 'alerta sem suspensão; nenhum cliente afetado'),
)
CAUSA = 'o site passou a sair de outro depósito, que o modelo não conhecia'
ACOES = (
    'retreinar o modelo com as semanas 8 a 12, com o depósito como entrada',
    'testar o critério por canal, que suspende uma semana antes',
    'prever na ficha a suspensão só do site',
    'anotar na ficha a menor mudança que o critério percebe',
)


def main():
    linhas = disjuntor()
    alerta = next(n for n, _, _, est in linhas if est == 'alerta')
    suspensa = next(n for n, _, _, est in linhas if est == 'suspensa')
    ruins = range(VIRADA, suspensa + 1)   # a suspensão vale da semana seguinte
    site = [e for n in ruins for e in semana(n) if e['site']]
    sem = [e for e in site if not e['sinal']]
    sinais = len(site) - len(sem)
    previstos = sum(e['pontuacao'] for e in sem)
    atrasos = sum(e['atrasou'] for e in sem)
    print('incidente  | INC-01 | regra do sinal, atraso-v3')
    print(f'severidade | {SEVERIDADE[1][0]}: {SEVERIDADE[1][1]}')
    print(f'semana {VIRADA:2d}  | o site muda de depósito; soube-se depois')
    print(f'semana {alerta:2d}  | alerta do disjuntor; a dona é avisada')
    print(f'semana {suspensa:2d}  | suspensa no fim da semana; '
          f'regra simples da {suspensa + 1} em diante')
    print(f'período    | semanas {VIRADA} a {suspensa}, decididas pela regra '
          'depois da mudança')
    print(f'site       | {len(site)} encomendas | {sinais} sinais | '
          f'{len(sem)} sem sinal')
    print(f'sem sinal  | atrasos {atrasos} | previstos pelo modelo '
          f'{previstos:.1f}')
    print(f'causa      | {CAUSA}')
    for k, acao in enumerate(ACOES, 1):
        print(f'ação {k}     | {acao}')
    print(f'religar    | só depois das ações 1 e 3; regra suspensa até a semana {SEMANAS}')


if __name__ == '__main__':
    main()
