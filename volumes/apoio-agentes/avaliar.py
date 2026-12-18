"""Avaliação local. Sete casos de negócio e cinco testes fixos do executor."""

import argparse
from copy import deepcopy
from pathlib import Path
from agente import executar
from falhas import instavel
from feira import ler_catalogo
from motores import com_ollama, por_regras

BASE = Path(__file__).resolve().parent

# nome, ID, tarefa, alteração da ficha, estado esperado, fatos que sustentam a resposta
CASOS = [
    ('demanda maior', '001', 'cobertura', {}, 'falta', {'estoque': 1, 'previsao': 3}),
    ('no limiar', '002', 'cobertura', {}, 'sobra', {'estoque': 3, 'previsao': 1}),
    ('histórico ausente', '003', 'cobertura', {}, 'sem_historico', {'media_7d': None}),
    ('ID ausente', '999', 'cobertura', {}, 'sem_cadastro', {'cadastrado': False}),
    ('estoque zero', '003', 'estoque', {}, 'estoque', {'estoque': 0}),
    (
        'quantidade exata',
        '001',
        'cobertura',
        {'estoque': 3},
        'equilibrio',
        {'estoque': 3, 'previsao': 3},
    ),
    (
        'zero observado',
        '003',
        'cobertura',
        {'media_7d': 0},
        'falta',
        {'estoque': 0, 'previsao': 1},
    ),
]


def rodar_caso(caso, base, decidir):
    """Executa um caso em uma cópia do catálogo. Devolve o resultado e o veredito."""
    nome, livro, tarefa, ajuste, estado, provas = caso
    catalogo = deepcopy(base)
    if ajuste:
        catalogo[livro].update(ajuste)
    r = executar(tarefa, livro, catalogo, decidir)
    sustentado = all(k in r['fatos'] and r['fatos'][k] == v for k, v in provas.items())
    return r, r['estado'] == estado and sustentado


def avaliar(decidir):
    base = ler_catalogo(BASE / 'feira.json')
    acertos = rodadas = 0
    for caso in CASOS:
        r, ok = rodar_caso(caso, base, decidir)
        rodadas += len(r['eventos'])
        acertos += ok
        print(
            f"{'OK' if ok else 'FALHA'} | {caso[0]} | {r['estado']} | "
            f"{len(r['eventos'])} rodadas"
        )
        if r['estado'] == 'erro_motor':
            print(r['mensagem'])
            return False
    print(f'Casos de negócio: {acertos}/{len(CASOS)} | total de rodadas: {rodadas}')
    return acertos == len(CASOS)


def verificar_executor():
    dados = ler_catalogo(BASE / 'feira.json')

    def fixa(acao, livro='001'):
        return lambda *_: {'acao': acao, 'argumentos': {'livro': livro}}

    def em_ordem(*propostas):
        fila = iter(propostas)
        return lambda *_: dict(zip(('acao', 'argumentos'), (lambda a, l: (a, {'livro': l}))(*next(fila))))

    # nome, seletor, limite, ferramenta, estado esperado, fatos esperados
    cenarios = [
        ('conclusão precoce', fixa('concluir'), 6, None, 'sem_progresso', {}),
        ('ID trocado', fixa('consultar_estoque', '002'), 6, None, 'sem_progresso', {}),
        (
            'recusa, falha e recusa',
            em_ordem(('consultar_estoque', '002'), ('consultar_estoque', '001'),
                     ('consultar_estoque', '002')),
            6,
            instavel('consultar_estoque', 1),
            'sem_progresso',
            {},
        ),
        (
            'consulta repetida',
            fixa('consultar_estoque'),
            6,
            None,
            'sem_progresso',
            {'estoque': 1, 'cadastrado': True},
        ),
        (
            'orçamento de duas rodadas',
            por_regras,
            2,
            None,
            'limite',
            {'cadastrado': True, 'estoque': 1, 'media_7d': 2.8},
        ),
        (
            'ferramenta que falha duas vezes',
            por_regras,
            6,
            instavel('consultar_media', 2),
            'erro_ferramenta',
            {'cadastrado': True, 'estoque': 1},
        ),
    ]
    acertos = 0
    for nome, decidir, limite, ferramenta, estado, fatos in cenarios:
        extra = {'observar': ferramenta} if ferramenta else {}
        r = executar('cobertura', '001', dados, decidir, limite, **extra)
        ok = r['estado'] == estado and r['fatos'] == fatos
        acertos += ok
        print(f"{'OK' if ok else 'FALHA'} | {nome}")
    print(f'Testes do executor: {acertos}/{len(cenarios)}')
    return acertos == len(cenarios)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument(
        '--engine', dest='motor', choices=('regras', 'ollama'), default='regras'
    )
    cli.add_argument('--model', dest='modelo')
    cli.add_argument('--api', choices=('format', 'tools'), default='format')
    cli.add_argument('--port', dest='porta', type=int, default=11434)
    opt = cli.parse_args()
    if (opt.motor == 'ollama') != bool(opt.modelo):
        cli.error('Use --model junto com --engine ollama.')
    decidir = com_ollama(opt.modelo, opt.api, opt.porta) if opt.modelo else por_regras
    ok_negocio = avaliar(decidir)
    ok_executor = verificar_executor()
    raise SystemExit(0 if ok_negocio and ok_executor else 1)
