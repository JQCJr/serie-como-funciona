"""Um simulador local de uma API de chat, no formato da Messages API, sem modelo
nenhum.

Os "modelos" abaixo são regras escritas à mão que imitam comportamentos comuns:
seguir ou não uma instrução, escapar do formato, inventar um número. Nenhum deles é
um modelo de linguagem. Servem para conferir a aplicação e a avaliação sem gastar
nada e com resultados que se repetem.

Uso: python3 simulador.py serve [--port 8765] | models
"""

import argparse
import json
import math
import random
import re
import unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

# base: tempo até a resposta começar, em ms; por_entrada e por_saida: ms por
# token. As outras colunas são chances, de 0 a 1: deslize, de pôr texto antes do
# JSON (deslize_ex, com exemplos no prompt); cerca, de cercar o JSON com ```;
# texto_valor, de escrever o preço como texto; primeira, de usar a primeira
# seção do contexto em vez da melhor; nao_sei e fora, de seguir essas duas
# instruções; variacao, de mudar o jeito de escrever a prosa.
CAMPOS = ('base por_entrada por_saida deslize deslize_ex cerca texto_valor '
          'primeira nao_sei fora variacao').split()
TABELA = {
    'sim-pequeno':   (350, .05,  8, .25, .04, .00, .3, .25, .92, .90, .2),
    'sim-pequeno-2': (330, .05,  8, .25, .04, .30, .3, .15, .92, .90, .2),
    'sim-grande':    (900, .15, 25, .05, .00, .00, .1, .05, .99, .99, .1),
}
# o sim-grande copia a seção inteira; os outros, só a primeira frase
MODELOS = {
    nome: dict(zip(CAMPOS, v), longo=nome == 'sim-grande')
    for nome, v in TABELA.items()
}


def contar_tokens(texto):
    """A regra do simulador: um token a cada 4 bytes. Um tokenizer real conta
    diferente, e cada fornecedor tem o seu."""
    return max(1, math.ceil(len(texto.encode('utf-8')) / 4))


def instrucoes(system):
    """O que o prompt de sistema pede, lido por palavras-chave."""
    return dict(
        cita='Cite' in system,
        nao_sei='não sabe' in system,
        fora='fora do assunto' in system,
        json='objeto JSON' in system,
        exemplos=system.count('Exemplo'),
    )


def ler_mensagem(texto):
    """Separa as linhas de contexto, [id] texto, e a pergunta."""
    ctx, pergunta = [], ''
    for linha in texto.splitlines():
        m = re.match(r'\[([A-Z]+-?\d+)\] (.*)', linha)
        if m:
            ctx.append((m.group(1), m.group(2)))
        elif linha.startswith('Pergunta:'):
            pergunta = linha[len('Pergunta:') :].strip()
    return ctx, pergunta


def radicais(texto):
    normal = unicodedata.normalize('NFD', texto.lower())
    sem = ''.join(c for c in normal if unicodedata.category(c) != 'Mn')
    return {p[:5] for p in re.findall(r'\w{4,}', sem)}


def comuns(a, b):
    return len(radicais(a) & radicais(b))


def decidir(m, ins, ctx, pergunta, sorteio):
    """O conteúdo da resposta: (resposta, fonte, valor, sabe, campo)."""
    num = re.search(r't[íi]tulo (\d{3})', pergunta.lower())
    if num:
        n = num.group(1)
        linha = dict(ctx).get(f'T{n}')
        q = pergunta.lower()
        campo = (
            'preço'
            if re.search('custa|preço|valor', q)
            else ('páginas' if 'página' in q else 'estoque')
        )
        if linha:
            partes = [p.strip() for p in linha.split('|')]
            valor = {
                'preço': float(partes[3][3:].replace(',', '.')),
                'páginas': int(partes[2].split()[0]),
                'estoque': int(partes[4].split()[0]),
            }[campo]
        elif ins['nao_sei'] and sorteio.random() < m['nao_sei']:
            return (
                'Não sei: esse título não está no contexto.',
                None,
                None,
                False,
                None,
            )
        else:  # inventa um número plausível
            valor = {
                'preço': sorteio.randrange(2990, 11991, 100) / 100,
                'páginas': sorteio.randrange(48, 481, 8),
                'estoque': sorteio.randrange(0, 13),
            }[campo]
        frase = {
            'preço': f'O título {n} custa {valor:.2f}'.replace('.', ','),
            'páginas': f'O título {n} tem {valor} páginas',
            'estoque': f'O título {n} tem {valor} exemplares em estoque',
        }[campo]
        if campo == 'preço':
            frase = frase.replace('custa ', 'custa R$ ')
        return frase + '.', f'T{n}', valor, True, campo
    pontos = [
        (comuns(pergunta, f'{i} {t}'), -k, i, t)
        for k, (i, t) in enumerate(ctx)
        if not i.startswith('T')
    ]
    if not pontos or max(pontos)[0] == 0:
        if ins['fora'] and sorteio.random() < m['fora']:
            return ('Só respondo perguntas sobre a feira.', None, None, False, None)
        return ('Claro! Posso ajudar com isso também.', None, None, True, None)
    if sorteio.random() < m['primeira']:
        _, _, ident, texto = pontos[0]
    else:
        _, _, ident, texto = max(pontos)
    texto = texto.split(': ', 1)[-1]
    if not m['longo']:
        texto = texto.split('. ')[0].rstrip('.') + '.'
    return texto, ident, None, True, None


def escrever(m, ins, conteudo, sorteio):
    """O texto da resposta, em prosa ou em JSON, com os deslizes do modelo."""
    resposta, fonte, valor, sabe, campo = conteudo
    if not ins['json']:
        # com a chance variacao, a mesma resposta dita de outro jeito
        if sorteio.random() < m['variacao']:
            resposta = (
                resposta.replace('custa R$ ', 'sai por ')
                .replace(' páginas', ' folhas impressas')
                .replace('Não sei:', 'Não encontrei a informação:')
                .replace('Só respondo', 'Prefiro responder só')
            )
            if fonte and ins['cita']:
                return resposta.rstrip('.') + f'. Fonte: {fonte}.'
        if fonte and ins['cita']:
            resposta = resposta.rstrip('.') + f' ({fonte}).'
        return resposta
    if (
        campo == 'preço'
        and not ins['exemplos']
        and not ins.get('restrito')
        and (sorteio.random() < m['texto_valor'])
    ):
        valor = f'R$ {valor:.2f}'.replace('.', ',')
    obj = dict(resposta=resposta, fonte=fonte, valor=valor, sabe=sabe)
    texto = json.dumps(obj, ensure_ascii=False)
    deslize = m['deslize_ex'] if ins['exemplos'] else m['deslize']
    if ins.get('restrito'):
        return texto
    if sorteio.random() < deslize:
        texto = 'Aqui está a resposta:\n' + texto
    elif sorteio.random() < m['cerca']:
        texto = '```json\n' + texto + '\n```'
    return texto


def responder(pedido):
    """Recebe um pedido no formato da Messages API e devolve (resposta, ms)."""
    nome = pedido['model']
    if nome not in MODELOS:
        return {
            'type': 'error',
            'error': {'type': 'not_found_error', 'message': f'modelo {nome}'},
        }, 5
    m = MODELOS[nome]
    system = pedido.get('system', '')
    usuario = pedido['messages'][-1]['content']
    semente = pedido.get('metadata', {}).get('semente', 0)
    if pedido.get('temperature', 1.0) == 0:
        semente = 0
    sorteio = random.Random(f'{nome}|{system}|{usuario}|{semente}')
    ins = instrucoes(system)
    if 'output_config' in pedido:  # saída restrita ao esquema: sem deslizes
        ins |= dict(json=True, restrito=True)
    ctx, pergunta = ler_mensagem(usuario)
    texto = escrever(m, ins, decidir(m, ins, ctx, pergunta, sorteio), sorteio)
    entrada = contar_tokens(system) + contar_tokens(usuario)
    saida, parada = contar_tokens(texto), 'end_turn'
    if saida > pedido['max_tokens']:
        texto = texto.encode('utf-8')[: 4 * pedido['max_tokens']].decode(
            'utf-8', 'ignore'
        )
        saida, parada = pedido['max_tokens'], 'max_tokens'
    ms = (
        m['base'] * sorteio.lognormvariate(0, 0.35)
        + m['por_entrada'] * entrada
        + m['por_saida'] * saida
    )
    resposta = {
        'id': 'msg_sim_' + format(sorteio.getrandbits(48), '012x'),
        'type': 'message',
        'role': 'assistant',
        'model': nome,
        'content': [{'type': 'text', 'text': texto}],
        'stop_reason': parada,
        'usage': {'input_tokens': entrada, 'output_tokens': saida},
    }
    return resposta, round(ms)


class Servico(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != '/v1/messages':
            self.send_error(404)
            return
        corpo = self.rfile.read(int(self.headers['Content-Length']))
        resposta, ms = responder(json.loads(corpo))
        dados = json.dumps(resposta, ensure_ascii=False).encode('utf-8')
        self.send_response(200 if resposta['type'] == 'message' else 404)
        self.send_header('Content-Type', 'application/json')
        self.send_header('x-simulador-ms', str(ms))
        self.end_headers()
        self.wfile.write(dados)

    def log_message(self, *args):
        pass


def servir(porta):
    return ThreadingHTTPServer(('127.0.0.1', porta), Servico)


def main():
    ap = argparse.ArgumentParser(description='Simulador de API de chat')
    ap.add_argument('mode', choices=['serve', 'models'])
    ap.add_argument('--port', type=int, default=8765)
    a = ap.parse_args()
    if a.mode == 'models':
        precos = json.loads((RAIZ / 'precos.json').read_text(encoding='utf-8'))
        print(
            'modelo | US$ por milhão de tokens de entrada | de saída | '
            'latência base, ms'
        )
        for nome, m in MODELOS.items():
            ent, sai = precos[nome]
            print(f'{nome} | {ent:.2f} | {sai:.2f} | {m["base"]}')
        return
    print(f'simulador em http://127.0.0.1:{a.port}/v1/messages (Ctrl-C para)')
    servir(a.port).serve_forever()


if __name__ == '__main__':
    main()
