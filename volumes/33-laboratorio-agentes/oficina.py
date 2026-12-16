"""Oficina do limiar: cinco médias para o livro 001, com o estoque fixo em 2."""

from copy import deepcopy
from pathlib import Path
from agente import executar
from feira import ler_catalogo
from motores import por_regras

base = ler_catalogo(Path(__file__).with_name('feira.json'))
print('média | previsão | estado | rodadas')
for media in (1.44, 1.45, 1.46, 0, None):
    catalogo = deepcopy(base)
    catalogo['001'].update(estoque=2, media_7d=media)
    r = executar('cobertura', '001', catalogo, por_regras)
    entrada = 'null' if media is None else str(media).replace('.', ',')
    previsao = r['fatos'].get('previsao', 'ausente')
    print(f"{entrada} | {previsao} | {r['estado']} | {len(r['eventos'])}")
