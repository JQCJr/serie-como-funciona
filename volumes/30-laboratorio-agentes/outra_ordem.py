"""Troque o seletor de ações e reutilize o executor e as ferramentas da feira."""

from pathlib import Path
from agente import executar
from feira import ler_catalogo
from motores import por_regras


def media_primeiro(tarefa, livro, fatos, eventos):
    if tarefa == 'cobertura' and not fatos:
        return {'acao': 'consultar_media', 'argumentos': {'livro': livro}}
    if 'media_7d' in fatos and fatos['media_7d'] is None:
        return {'acao': 'concluir', 'argumentos': {'livro': livro}}
    return por_regras(tarefa, livro, fatos, eventos)


if __name__ == '__main__':
    dados = ler_catalogo(Path(__file__).with_name('feira.json'))
    for politica in (por_regras, media_primeiro):
        r = executar('cobertura', '003', dados, politica)
        caminho = ' > '.join(e['acao'] for e in r['eventos'])
        print(f"{politica.__name__}: {caminho} | {r['estado']}")
