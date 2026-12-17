"""O assistente da feira: monta o pedido, chama o modelo e lê a resposta.

Uso: python3 app.py ask "pergunta" [--prompt v4] [--model sim-pequeno] [--schema]
[--real]
python3 app.py request "pergunta" [--prompt v4]
"""

import argparse
import json
import re
import time

from cliente import chamar, pedacos_local, usar_local
from feira import RAIZ, contexto, mostrar

ESQUEMA = {
    'resposta': (str,),
    'fonte': (str, type(None)),
    'valor': (int, float, type(None)),
    'sabe': (bool,),
}
# o mesmo esquema em JSON Schema, para a saída estruturada da API
JSON_SCHEMA = {
    'type': 'object',
    'properties': {
        'resposta': {'type': 'string'},
        'fonte': {'anyOf': [{'type': 'string'}, {'type': 'null'}]},
        'valor': {'anyOf': [{'type': 'number'}, {'type': 'null'}]},
        'sabe': {'type': 'boolean'},
    },
    'required': ['resposta', 'fonte', 'valor', 'sabe'],
    'additionalProperties': False,
}


def montar(
    pergunta,
    prompt='v4',
    modelo='sim-pequeno',
    k=3,
    max_tokens=300,
    temperatura=0,
    semente=0,
    esquema=False,
):
    """O pedido no formato da Messages API. Com esquema, pede a saída estruturada: a
    API só devolve JSON que segue o JSON_SCHEMA."""
    system = (RAIZ / 'prompts' / f'{prompt}.txt').read_text(encoding='utf-8')
    usuario = (
        'Contexto:\n'
        + '\n'.join(contexto(pergunta, k))
        + f'\n\nPergunta: {pergunta}'
    )
    pedido = {
        'model': modelo,
        'max_tokens': max_tokens,
        'temperature': temperatura,
        'system': system.strip(),
        'messages': [{'role': 'user', 'content': usuario}],
        'metadata': {'semente': semente},
    }
    if esquema:
        pedido['output_config'] = {
            'format': {'type': 'json_schema', 'schema': JSON_SCHEMA}
        }
    return pedido


def conferir_esquema(obj):
    """None se o objeto tem exatamente os quatro campos, com os tipos certos; senão,
    o primeiro problema."""
    if not isinstance(obj, dict):
        return 'não é um objeto'
    if set(obj) != set(ESQUEMA):
        return f'campos {sorted(obj)}'
    for campo, tipos in ESQUEMA.items():
        v = obj[campo]
        if not isinstance(v, tipos) or (campo == 'valor' and isinstance(v, bool)):
            return f'{campo} com tipo {type(v).__name__}'
    return None


def ler_json(texto, tolerante=False):
    """Estrito: o texto inteiro é o JSON. Tolerante: tira as cercas de código e pega
    do primeiro { ao último }."""
    if tolerante:
        texto = re.sub(r'```(json)?', '', texto)
        ini, fim = texto.find('{'), texto.rfind('}')
        texto = texto[ini : fim + 1] if ini >= 0 else texto
    try:
        obj = json.loads(texto)
    except json.JSONDecodeError:
        return None, 'JSON inválido'
    problema = conferir_esquema(obj)
    return (None, problema) if problema else (obj, None)


def ler_prosa(texto):
    """Para os prompts sem JSON: os campos tirados do texto por expressões."""
    baixo = texto.lower()
    sabe = not re.search(r'não sei|só respondo', baixo)
    fonte = re.search(r'\(([A-Z]+-\d+|T\d{3})\)', texto)
    valor = re.search(r'R\$ (\d+,\d{2})|(\d+) páginas|(\d+) exemplares', texto)
    if valor:
        bruto = next(g for g in valor.groups() if g)
        valor = float(bruto.replace(',', '.')) if ',' in bruto else int(bruto)
    return dict(
        resposta=texto,
        fonte=fonte.group(1) if fonte else None,
        valor=valor,
        sabe=sabe,
    )


def perguntar(
    pergunta,
    prompt='v4',
    modelo='sim-pequeno',
    real=False,
    tolerante=False,
    **opcoes,
):
    pedido = montar(pergunta, prompt, modelo, **opcoes)
    resposta, ms = chamar(pedido, real=real)
    texto = ''.join(b['text'] for b in resposta['content'] if b['type'] == 'text')
    if 'objeto JSON' in pedido['system'] or 'output_config' in pedido:
        campos, problema = ler_json(texto, tolerante)
    else:
        campos, problema = ler_prosa(texto), None
    return dict(
        texto=texto,
        campos=campos,
        problema=problema,
        ms=ms,
        parada=resposta['stop_reason'],
        modelo=resposta['model'],
        entrada=resposta['usage']['input_tokens'],
        saida=resposta['usage']['output_tokens'],
    )


def aos_pedacos(pergunta, prompt, modelo):
    """Mostra o texto enquanto chega; mede o primeiro pedaço e a resposta inteira."""
    pedido = montar(pergunta, prompt, modelo)
    inicio, primeiro, partes = time.perf_counter(), None, []
    for pedaco in pedacos_local(pedido):
        if primeiro is None:
            primeiro = round((time.perf_counter() - inicio) * 1000)
        partes.append(pedaco)
        print(pedaco, end='', flush=True)
    total = round((time.perf_counter() - inicio) * 1000)
    print()
    texto = ''.join(partes)
    if 'objeto JSON' in pedido['system']:
        campos, problema = ler_json(texto)
        lido = json.dumps(campos, ensure_ascii=False) if campos else problema
        print(f'campos | {lido}')
    print(
        f'primeiro pedaço | {primeiro} ms | resposta inteira | {total} ms | '
        f'{len(partes)} pedaços'
    )


def main():
    ap = argparse.ArgumentParser(description='O assistente da feira')
    ap.add_argument('mode', choices=['ask', 'request'])
    ap.add_argument('pergunta')
    ap.add_argument('--prompt', default='v4')
    ap.add_argument('--model', default='sim-pequeno')
    ap.add_argument('--real', action='store_true')
    ap.add_argument('--schema', action='store_true')
    ap.add_argument('--local', metavar='URL')
    ap.add_argument(
        '--stream', action='store_true', help='aos pedaços; pede --local'
    )
    a = ap.parse_args()
    if a.local:
        usar_local(a.local)
    if a.stream:
        if not a.local:
            ap.error('--stream pede --local')
        return aos_pedacos(a.pergunta, a.prompt, a.model)
    if a.mode == 'request':
        pedido = montar(a.pergunta, a.prompt, a.model)
        mostrar(pedido['messages'][0]['content'])
        return
    r = perguntar(a.pergunta, a.prompt, a.model, a.real, esquema=a.schema)
    mostrar(f'texto | {r["texto"]}')
    mostrar(f'campos | {json.dumps(r["campos"], ensure_ascii=False)}')
    if r['problema']:
        print(f'problema | {r["problema"]}')
    print(
        f'tokens | {r["entrada"]} de entrada, {r["saida"]} de saída | '
        f'{r["ms"]} ms | {r["parada"]}'
    )


if __name__ == '__main__':
    main()
