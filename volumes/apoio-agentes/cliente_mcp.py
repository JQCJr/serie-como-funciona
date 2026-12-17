"""Abre o servidor_mcp.py como outro processo e conversa com ele pelo protocolo
MCP: descobre o servidor, lista as ferramentas, chama três e testa três erros.

Uso: python3 cliente_mcp.py
"""

import json
import subprocess
import sys
from pathlib import Path

P = 'io.modelcontextprotocol/'
META = {
    P + 'protocolVersion': '2026-07-28',
    P + 'clientInfo': {'name': 'cliente-da-feira', 'version': '1.0.0'},
    P + 'clientCapabilities': {},
}


class Conexao:
    def __init__(self):
        programa = Path(__file__).resolve().parent / 'servidor_mcp.py'
        self.p = subprocess.Popen(
            [sys.executable, str(programa)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding='utf-8',
        )
        self.n = 0

    def pedir(self, metodo, params=None, meta=META):
        self.n += 1
        params = dict(params or {})
        if meta is not None:
            params['_meta'] = meta
        pedido = {'jsonrpc': '2.0', 'id': self.n, 'method': metodo, 'params': params}
        self.p.stdin.write(json.dumps(pedido, ensure_ascii=False) + '\n')
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def fechar(self):
        self.p.stdin.close()
        self.p.wait()


def main():
    c = Conexao()
    r = c.pedir('server/discover')['result']
    print('→ server/discover')
    nome = r['_meta'][P + 'serverInfo']['name']
    versoes, capac = ', '.join(r['supportedVersions']), ', '.join(r['capabilities'])
    print(f'  servidor: {nome} | versões: {versoes} | capacidades: {capac}')
    r = c.pedir('tools/list')['result']
    print('→ tools/list')
    for t in r['tools']:
        args = ', '.join(t['inputSchema'].get('properties', {})) or 'nenhum'
        so_le = t['annotations']['readOnlyHint']
        print(f"  {t['name']} | argumentos: {args} | só lê: {so_le}")
    for nome, args in (
        ('consultar_estoque', {'livro': '001'}),
        ('consultar_media', {'livro': '003'}),
        ('consultar_estoque', {'livro': '1'}),
    ):
        r = c.pedir('tools/call', {'name': nome, 'arguments': args})['result']
        print(f'→ tools/call {nome} {json.dumps(args)}')
        print(f"  isError: {r['isError']} | {r['content'][0]['text']}")
    r = c.pedir('tools/call', {'name': 'consultar_regulamento', 'arguments': {}})[
        'result'
    ]
    print('→ tools/call consultar_regulamento {}')
    for linha in r['structuredContent']['trecho'].split('\n'):
        print(f'  | {linha}')
    print('Três pedidos errados:')
    for rotulo, metodo, params, meta in (
        ('sem _meta', 'tools/list', None, None),
        (
            'versão de 2025',
            'tools/list',
            None,
            {**META, P + 'protocolVersion': '2025-11-25'},
        ),
        (
            'ferramenta que apaga',
            'tools/call',
            {'name': 'apagar_reserva', 'arguments': {}},
            META,
        ),
    ):
        e = c.pedir(metodo, params, meta)['error']
        extra = f" | aceita: {e['data']['supported']}" if 'data' in e else ''
        print(f"  {rotulo}: erro {e['code']} | {e['message']}{extra}")
    c.fechar()


if __name__ == '__main__':
    main()
