"""O servidor MCP da feira num cliente de verdade, como o app Claude do Mac.

Uso: python3 extras/mcp_claude.py            (quem o abre é o cliente)
     python3 extras/mcp_claude.py config     (mostra o trecho para a configuração)
     python3 extras/mcp_claude.py registro   (resume o que o cliente pediu)
Usa o atender() de servidor_mcp.py sem mudança. Um cliente que ainda começa com o
aperto de mão das revisões anteriores (initialize) recebe a resposta antiga, e os
pedidos seguintes ganham o _meta da revisão 2026-07-28 antes de chegar ao atender().
Cada pedido e cada resposta vão para mcp-claude.log, na pasta do volume.
"""

import json
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI))
from feira import ler_catalogo  # noqa: E402
from servidor_mcp import EU, VERSOES, ErroRPC, P, atender  # noqa: E402

ANTIGAS = ['2025-11-25', '2025-06-18', '2025-03-26']  # as do aperto de mão
LOG = AQUI / 'mcp-claude.log'


def registrar(direcao, msg):
    with LOG.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'t': round(time.time(), 3), direcao: msg}, ensure_ascii=False) + '\n')


def responder(pedido, catalogo, estado):
    metodo = pedido.get('method')
    if metodo == 'initialize':
        pedida = pedido['params'].get('protocolVersion')
        estado['versao'] = pedida if pedida in ANTIGAS else ANTIGAS[0]
        estado['cliente'] = pedido['params'].get('clientInfo')
        return {'protocolVersion': estado['versao'], 'capabilities': {'tools': {}},
                'serverInfo': EU[P + 'serverInfo'],
                'instructions': 'Ferramentas de leitura da feira. Nenhuma altera dados.'}
    if metodo == 'ping':
        return {}
    params = pedido.setdefault('params', {})
    meta = params.setdefault('_meta', {})
    if estado.get('versao') and P + 'protocolVersion' not in meta:
        meta[P + 'protocolVersion'] = VERSOES[0]
        meta[P + 'clientCapabilities'] = {}
    resultado = atender(pedido, catalogo)
    if estado.get('versao'):
        resultado = {k: v for k, v in resultado.items() if k not in ('ttlMs', 'cacheScope')}
        return resultado
    return {'resultType': 'complete', **resultado, '_meta': EU}


def servir():
    catalogo = ler_catalogo(AQUI / 'feira.json')
    estado = {}
    for linha in sys.stdin:
        if not linha.strip():
            continue
        pedido = json.loads(linha)
        registrar('recebido', pedido)
        if 'id' not in pedido:  # notificação: não tem resposta
            continue
        resposta = {'jsonrpc': '2.0', 'id': pedido['id']}
        try:
            resposta['result'] = responder(pedido, catalogo, estado)
        except ErroRPC as e:
            resposta['error'] = {'code': e.codigo, 'message': e.mensagem,
                                 **({'data': e.dados} if e.dados else {})}
        registrar('enviado', resposta)
        print(json.dumps(resposta, ensure_ascii=False), flush=True)


def config():
    trecho = {'mcpServers': {'feira-de-livros': {
        'command': sys.executable, 'args': [str(Path(__file__).resolve())]}}}
    print(json.dumps(trecho, ensure_ascii=False, indent=2))


def resumo():
    if not LOG.exists():
        sys.exit('mcp-claude.log ainda não existe: o cliente não abriu o servidor.')
    for linha in LOG.read_text(encoding='utf-8').splitlines():
        x = json.loads(linha)
        hora = time.strftime('%H:%M:%S', time.localtime(x['t']))
        if 'recebido' in x:
            p = x['recebido']
            extra = ''
            if p.get('method') == 'initialize':
                extra = (f" | versão {p['params'].get('protocolVersion')} | "
                         f"{(p['params'].get('clientInfo') or {}).get('name')}")
            elif p.get('method') == 'tools/call':
                extra = f" | {p['params'].get('name')} {json.dumps(p['params'].get('arguments'))}"
            print(f'{hora} <- {p.get("method")}{extra}')
        else:
            r = x['enviado']
            if 'error' in r:
                print(f"{hora} -> erro {r['error']['code']}: {r['error']['message']}")
            elif 'content' in r.get('result', {}):
                print(f"{hora} -> {r['result']['content'][0]['text'][:80]}")


if __name__ == '__main__':
    {'config': config, 'registro': resumo}.get(sys.argv[1] if len(sys.argv) > 1 else '', servir)()
