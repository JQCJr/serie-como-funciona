"""Um servidor MCP mínimo, só com a biblioteca padrão: as ferramentas de leitura
da feira, pela entrada e pela saída padrão, uma mensagem JSON por linha.

Segue a revisão 2026-07-28 do protocolo: sem aperto de mão inicial; cada pedido
traz a versão e as capacidades do cliente no campo _meta.
Uso: python3 servidor_mcp.py   (quem o abre é o cliente_mcp.py)
"""

import json
import sys

from feira import BASE, FERRAMENTAS, ler_catalogo, observar

VERSOES = ['2026-07-28']
P = 'io.modelcontextprotocol/'
EU = {P + 'serverInfo': {'name': 'feira-de-livros', 'version': '1.0.0'}}
LIVRO = {
    'type': 'object',
    'properties': {'livro': {'type': 'string', 'pattern': '^[0-9]{3}$'}},
    'required': ['livro'],
    'additionalProperties': False,
}
SEM_ARGUMENTOS = {'type': 'object', 'additionalProperties': False}
# Só as ferramentas que leem. Prever e concluir ficam com a aplicação.
OFERTA = {
    'consultar_estoque': LIVRO,
    'consultar_media': LIVRO,
    'consultar_regulamento': SEM_ARGUMENTOS,
}


def ferramentas():
    return [
        {
            'name': nome,
            'description': FERRAMENTAS[nome],
            'inputSchema': esquema,
            'annotations': {'readOnlyHint': True},
        }
        for nome, esquema in OFERTA.items()
    ]


def chamar(params, catalogo):
    nome, args = params.get('name'), params.get('arguments') or {}
    if nome not in OFERTA:
        raise ErroRPC(-32602, f'Ferramenta desconhecida: {nome}')
    livro = args.get('livro')
    if OFERTA[nome] is LIVRO:
        if not isinstance(livro, str) or len(livro) != 3 or not livro.isdigit():
            # erro da ferramenta, e não do protocolo: o modelo pode corrigir e tentar
            texto = 'Informe o livro com três algarismos, como "001".'
            return {'content': [{'type': 'text', 'text': texto}], 'isError': True}
    fatos = observar(nome, livro, {}, catalogo)
    return {
        'content': [{'type': 'text', 'text': json.dumps(fatos, ensure_ascii=False)}],
        'structuredContent': fatos,
        'isError': False,
    }


class ErroRPC(Exception):
    def __init__(self, codigo, mensagem, dados=None):
        super().__init__(mensagem)
        self.codigo, self.mensagem, self.dados = codigo, mensagem, dados


def atender(pedido, catalogo):
    meta = (pedido.get('params') or {}).get('_meta') or {}
    versao = meta.get(P + 'protocolVersion')
    if versao is None or P + 'clientCapabilities' not in meta:
        raise ErroRPC(-32602, 'Faltam protocolVersion ou clientCapabilities em _meta')
    if versao not in VERSOES:
        raise ErroRPC(
            -32022,
            'Unsupported protocol version',
            {'supported': VERSOES, 'requested': versao},
        )
    metodo = pedido.get('method')
    if metodo == 'server/discover':
        return {
            'supportedVersions': VERSOES,
            'capabilities': {'tools': {}},
            'instructions': 'Ferramentas de leitura da feira. Nenhuma altera dados.',
            'ttlMs': 3600000,
            'cacheScope': 'public',
        }
    if metodo == 'tools/list':
        return {'tools': ferramentas(), 'ttlMs': 3600000, 'cacheScope': 'public'}
    if metodo == 'tools/call':
        return chamar(pedido['params'], catalogo)
    raise ErroRPC(-32601, f'Método desconhecido: {metodo}')


def main():
    catalogo = ler_catalogo(BASE / 'feira.json')
    for linha in sys.stdin:
        if not linha.strip():
            continue
        pedido = json.loads(linha)
        resposta = {'jsonrpc': '2.0', 'id': pedido.get('id')}
        try:
            resultado = atender(pedido, catalogo)
            resposta['result'] = {'resultType': 'complete', **resultado, '_meta': EU}
        except ErroRPC as e:
            erro = {'code': e.codigo, 'message': e.mensagem}
            if e.dados:
                erro['data'] = e.dados
            resposta['error'] = erro
        print(json.dumps(resposta, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
