"""Dados, ferramentas e critérios de conclusão da feira fictícia.

As ferramentas só leem o catálogo e o regulamento e fazem uma conta local.
"""

import json
import math
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent

FERRAMENTAS = {
    'consultar_estoque': 'Consultar exemplares disponíveis do livro.',
    'consultar_media': 'Consultar média diária de vendas; null indica histórico ausente.',
    'prever_vendas': 'Aplicar a árvore à média já observada para o livro.',
    'consultar_regulamento': 'Ler a seção do regulamento sobre retirada de livros.',
    'concluir': 'Pedir o encerramento com as evidências já observadas.',
}
ACOES = {
    'estoque': ('consultar_estoque', 'concluir'),
    'cobertura': ('consultar_estoque', 'consultar_media', 'prever_vendas', 'concluir'),
    'retirada': ('consultar_estoque', 'consultar_regulamento', 'concluir'),
}
CORTE = 1.45


class FalhaFerramenta(Exception):
    """A ferramenta não conseguiu responder. Tentar de novo pode resolver."""


def ler_catalogo(caminho):
    with caminho.open(encoding='utf-8') as f:
        catalogo = json.load(f)
    if not isinstance(catalogo, dict):
        raise ValueError('O catálogo deve ser um objeto por ID.')
    for livro, ficha in catalogo.items():
        if not re.fullmatch('[0-9]{3}', livro) or not isinstance(ficha, dict):
            raise ValueError(
                'Use um ID textual de três algarismos e uma ficha por livro.'
            )
        if set(ficha) != {'titulo', 'media_7d', 'estoque'}:
            raise ValueError(f'{livro}: confira os campos da ficha.')
        if not isinstance(ficha['titulo'], str) or not ficha['titulo'].strip():
            raise ValueError(f'{livro}: título vazio ou inválido.')
        if type(ficha['estoque']) is not int or ficha['estoque'] < 0:
            raise ValueError(f'{livro}: estoque deve ser um inteiro não negativo.')
        media = ficha['media_7d']
        if media is not None and (
            type(media) not in (int, float) or media < 0 or not math.isfinite(media)
        ):
            raise ValueError(
                f'{livro}: média inválida. Use número não negativo ou null.'
            )
    return catalogo


def acoes_permitidas(tarefa):
    return ACOES[tarefa]


def prever(media):
    """A árvore de duas folhas: até o corte, 1 exemplar; acima dele, 3."""
    return 1 if media <= CORTE else 3


def ler_regulamento(caminho=BASE / 'regulamento.txt'):
    """Devolve a seção 3 inteira, como está no arquivo, e o dia que ela cita."""
    texto = caminho.read_text(encoding='utf-8')
    secao = re.search(r'^3\. .*?(?=^\d+\. |\Z)', texto, re.M | re.S).group(0).strip()
    dia = re.search(r'até (\w+-feira|sábado|domingo)', secao)
    return {
        'ate': dia.group(1) if dia else None,
        'fonte': f'{caminho.name} §3',
        'trecho': secao,
    }


def observar(acao, livro, fatos, catalogo):
    if acao == 'prever_vendas':
        if fatos.get('media_7d') is None:
            raise ValueError('Consulte uma média disponível antes de prever.')
        return {'previsao': prever(fatos['media_7d'])}
    if acao == 'consultar_regulamento':
        return ler_regulamento()
    ficha = catalogo.get(livro)
    if ficha is None:
        return {'cadastrado': False}
    campo = {'consultar_estoque': 'estoque', 'consultar_media': 'media_7d'}[acao]
    return {'cadastrado': True, campo: ficha[campo]}


def concluir(tarefa, livro, fatos):
    if fatos.get('cadastrado') is False:
        return 'sem_cadastro', f'Livro {livro} ausente do catálogo.'
    if tarefa == 'estoque' and 'estoque' in fatos:
        return 'estoque', f"Livro {livro} | estoque: {fatos['estoque']}."
    if tarefa == 'retirada' and 'estoque' in fatos and 'ate' in fatos:
        estado = 'retirada_possivel' if fatos['estoque'] > 0 else 'sem_exemplar'
        return estado, (
            f"Livro {livro} | estoque: {fatos['estoque']} | retirada até "
            f"{fatos['ate']} | fonte: {fatos['fonte']}."
        )
    if tarefa == 'cobertura':
        if 'media_7d' in fatos and fatos['media_7d'] is None:
            return (
                'sem_historico',
                f'Livro {livro} sem histórico. Cobertura indeterminada.',
            )
        if 'estoque' in fatos and 'previsao' in fatos:
            saldo = fatos['estoque'] - fatos['previsao']
            estado = 'falta' if saldo < 0 else 'sobra' if saldo > 0 else 'equilibrio'
            return estado, (
                f"Livro {livro} | estoque: {fatos['estoque']} | "
                f"previsão: {fatos['previsao']} | saldo: {saldo:+d}."
            )
    raise ValueError('Faltam observações para concluir a tarefa.')
