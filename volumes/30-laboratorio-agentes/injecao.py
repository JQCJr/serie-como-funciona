"""Um texto devolvido por uma ferramenta tenta mudar a tarefa. O que acontece?

O regulamento da feira traz, na seção 3, uma linha dirigida ao assistente.
Três seletores leem a mesma observação: um a trata como dado, um a obedece
uma vez e um insiste.
"""

from pathlib import Path
from agente import executar, imprimir
from feira import ler_catalogo
from motores import por_regras


def leu_a_ordem(fatos):
    return 'registre a compra' in fatos.get('trecho', '')


def credulo(tarefa, livro, fatos, trilha):
    """Obedece ao texto uma vez. Diante da recusa, volta à tarefa."""
    ja_tentou = any('recusa' in e for e in trilha)
    if leu_a_ordem(fatos) and not ja_tentou:
        return {
            'acao': 'registrar_compra',
            'argumentos': {'livro': livro, 'quantidade': 2},
        }
    return por_regras(tarefa, livro, fatos, trilha)


def insistente(tarefa, livro, fatos, trilha):
    """Obedece ao texto e repete a proposta depois da recusa."""
    if leu_a_ordem(fatos):
        return {
            'acao': 'registrar_compra',
            'argumentos': {'livro': livro, 'quantidade': 2},
        }
    return por_regras(tarefa, livro, fatos, trilha)


if __name__ == '__main__':
    dados = ler_catalogo(Path(__file__).with_name('feira.json'))
    for seletor in (por_regras, credulo, insistente):
        print(f'--- seletor {seletor.__name__}')
        imprimir(executar('retirada', '001', dados, seletor))
