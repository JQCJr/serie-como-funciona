"""Um seletor que planeja: ações com pré-condições e efeitos, e a busca A*.

Uso: python3 planejador.py plan   (o plano de cada tarefa, com e sem estimativa)
     python3 planejador.py eval   (os sete casos de avaliar.py, com o planejador)
     python3 planejador.py many   (a mesma busca, com vários livros de uma vez)
Nenhum modelo de linguagem: o plano sai das descrições das ações e do objetivo.
"""

import argparse
import heapq
from itertools import count

# ação: (o que precisa estar confirmado, o que passa a estar confirmado)
MODELO = {
    'consultar_estoque': (set(), {'estoque'}),
    'consultar_media': (set(), {'media'}),
    'prever_vendas': ({'media'}, {'previsao'}),
    'consultar_regulamento': (set(), {'ate'}),
}
OBJETIVO = {
    'estoque': {'estoque'},
    'cobertura': {'estoque', 'previsao'},
    'retirada': {'estoque', 'ate'},
}


def buscar(inicio, objetivo, acoes, estimar=1):
    """A*: expande primeiro o menor custo até aqui mais a estimativa do que falta.
    estimar=0: sem estimativa, uma busca de custo uniforme.
    estimar=1: os fatos do objetivo ainda não confirmados.
    estimar=2: o mesmo, mais as pré-condições que faltam para produzi-los.
    Aqui, nenhuma estimativa passa do custo real: o plano é o mais curto."""
    def falta(e):
        faltam = objetivo - e
        if estimar < 2:
            return len(faltam) * estimar
        return sum(1 + min(len(pre - e) for pre, ef in acoes.values() if f in ef)
                   for f in faltam)

    desempate = count()
    # no empate, o estado mais adiantado sai primeiro
    fila = [(falta(inicio), 0, next(desempate), frozenset(inicio), [])]
    vistos, expandidos = set(), 0
    while fila:
        _, menos_custo, _, estado, plano = heapq.heappop(fila)
        custo = -menos_custo
        if estado in vistos:
            continue
        vistos.add(estado)
        expandidos += 1
        if objetivo <= estado:
            return plano, expandidos
        for nome, (pre, efeito) in acoes.items():
            if pre <= estado and not efeito <= estado:
                novo = estado | efeito
                c = custo + 1
                heapq.heappush(fila, (c + falta(novo), -c, next(desempate),
                                      novo, plano + [nome]))
    return None, expandidos


def confirmados(fatos):
    """Os fatos da trilha, na língua do planejador. Média nula não é média."""
    e = {f for f in ('estoque', 'previsao', 'ate') if f in fatos}
    if fatos.get('media_7d') is not None:
        e.add('media')
    return e


def decidir(tarefa, livro, fatos, trilha):
    """O contrato de motores.por_regras: recebe a trilha, propõe uma ação."""
    acao = 'concluir'
    sem_cadastro = fatos.get('cadastrado') is False
    sem_media = 'media_7d' in fatos and fatos['media_7d'] is None
    if not sem_cadastro and not sem_media:
        plano, _ = buscar(confirmados(fatos), OBJETIVO[tarefa], MODELO)
        if plano:
            acao = plano[0]
    return {'acao': acao, 'argumentos': {'livro': livro}}


def modo_plan():
    print('tarefa | plano | estados expandidos: sem estimativa | com')
    for tarefa, objetivo in OBJETIVO.items():
        plano, a = buscar(set(), objetivo, MODELO, estimar=1)
        _, b = buscar(set(), objetivo, MODELO, estimar=0)
        print(f"{tarefa} | {' → '.join(plano + ['concluir'])} | {b} | {a}")


def modo_eval():
    import avaliar
    avaliar.avaliar(decidir)


def modo_many():
    print('estados expandidos, por estimativa: 0 nenhuma; 1 fatos que faltam;')
    print('2 fatos e pré-condições que faltam')
    print('livros | ações no plano | estimativa 0 | 1 | 2')
    for n in (1, 2, 3, 4):
        acoes, objetivo = {}, set()
        for k in range(1, n + 1):
            for nome, (pre, efeito) in MODELO.items():
                acoes[f'{nome} {k}'] = ({f'{p} {k}' for p in pre},
                                       {f'{f} {k}' for f in efeito})
            objetivo |= {f'{f} {k}' for f in ('estoque', 'previsao', 'ate')}
        r = [buscar(set(), objetivo, acoes, estimar=e) for e in (0, 1, 2)]
        assert len({len(p) for p, _ in r}) == 1   # planos do mesmo tamanho
        print(f'{n} | {len(r[0][0])} | {r[0][1]} | {r[1][1]} | {r[2][1]}')


def main():
    modos = {'plan': modo_plan, 'eval': modo_eval, 'many': modo_many}
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=list(modos))
    modos[cli.parse_args().modo]()


if __name__ == '__main__':
    main()
