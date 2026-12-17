"""Ferramentas que falham de propósito, para ver como o executor reage."""

from pathlib import Path
import feira
from feira import FalhaFerramenta


def instavel(acao_alvo, vezes):
    """Devolve uma versão de observar em que acao_alvo falha nas primeiras chamadas."""
    restantes = [vezes]

    def observar(acao, livro, fatos, catalogo):
        if acao == acao_alvo and restantes[0] > 0:
            restantes[0] -= 1
            raise FalhaFerramenta(f'{acao}: tempo de espera esgotado (falha simulada)')
        return feira.observar(acao, livro, fatos, catalogo)

    return observar


if __name__ == '__main__':
    from agente import executar, imprimir
    from motores import por_regras

    dados = feira.ler_catalogo(Path(__file__).with_name('feira.json'))
    for vezes in (1, 2):
        print(f'--- consultar_media falha {vezes} vez(es)')
        ferramenta = instavel('consultar_media', vezes)
        imprimir(executar('cobertura', '001', dados, por_regras, observar=ferramenta))
