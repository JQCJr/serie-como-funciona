"""Quanto texto o modelo recebe em cada rodada? Meça os dois formatos de pedido."""

import json
from pathlib import Path
from agente import executar
from feira import ler_catalogo
from motores import pedido_format, pedido_tools, por_regras

dados = ler_catalogo(Path(__file__).with_name('feira.json'))
final = executar('cobertura', '001', dados, por_regras)

print('rodada | fatos conhecidos | caracteres do pedido: format | tools')
fatos, total = {}, {'format': 0, 'tools': 0}
for n, evento in enumerate(final['eventos']):
    trilha = final['eventos'][:n]
    tamanho = {}
    for nome, montar in (('format', pedido_format), ('tools', pedido_tools)):
        pedido = montar('modelo', 'cobertura', '001', fatos, trilha)
        tamanho[nome] = len(json.dumps(pedido, ensure_ascii=False))
        total[nome] += tamanho[nome]
    print(f"{n + 1} | {len(fatos)} | {tamanho['format']} | {tamanho['tools']}")
    if evento['acao'] != 'concluir':
        fatos.update(evento['resultado'])
print(
    f"soma das {len(final['eventos'])} rodadas | | {total['format']} | {total['tools']}"
)
