"""O par de produção do continuo.py: os mesmos 16 pedidos num servidor de verdade,
o mlx_lm.server, um por vez e em batch contínuo.

Uso: python3 extras/lote_mlx.py [--modelo PASTA] [--porta 8091]
Pede: python3 -m pip install mlx-lm (só em Mac com Apple Silicon) e um modelo MLX.
Sem --modelo, usa ~/serie-modelos/qwen7b-4bit, do volume do Hugging Face, ou o Qwen de 0,5 bilhão
do cache do Hugging Face. O programa abre o servidor duas vezes, mede e fecha.
"""

import argparse
import http.client
import json
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI))
from continuo import tamanhos  # noqa: E402

PEDIDO = 'Conte de 1 a 1000, em algarismos, separando os números por vírgula.'
MODOS = [('um por vez', ['--decode-concurrency', '1', '--prompt-concurrency', '1']),
         ('contínuo', ['--decode-concurrency', '16', '--prompt-concurrency', '8'])]
PEQUENO = ('Qwen/Qwen2.5-0.5B-Instruct', '7ae557604adf67be50417f59c2c2f167def9a775')


def modelo_padrao():
    grande = Path.home() / 'serie-modelos' / 'qwen7b-4bit'
    if (grande / 'config.json').exists():
        return str(grande)
    from huggingface_hub import snapshot_download
    try:
        return snapshot_download(PEQUENO[0], revision=PEQUENO[1], local_files_only=True,
                                 allow_patterns=['*.json', '*.safetensors', '*.txt'])
    except Exception:
        sys.exit('nenhum modelo: converta antes o 7B, como no volume do Hugging Face, ou passe --modelo')


def chamar(porta, max_tokens):
    corpo = {'messages': [{'role': 'user', 'content': PEDIDO}],
             'max_tokens': max_tokens, 'temperature': 0.0}
    t0 = time.perf_counter()
    c = http.client.HTTPConnection('127.0.0.1', porta, timeout=600)
    c.request('POST', '/v1/chat/completions', json.dumps(corpo),
              {'Content-Type': 'application/json'})
    r = json.loads(c.getresponse().read())
    c.close()
    return time.perf_counter() - t0, r['usage']['completion_tokens']


def pronto(porta, limite=300):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            c = http.client.HTTPConnection('127.0.0.1', porta, timeout=2)
            c.request('GET', '/v1/models')
            if c.getresponse().status == 200:
                return True
        except OSError:
            time.sleep(1)
    return False


def medir(modelo, porta, opcoes, resp):
    log = open(AQUI / 'lote-mlx-servidor.log', 'a', encoding='utf-8')
    srv = subprocess.Popen([sys.executable, '-m', 'mlx_lm.server', '--model', modelo,
                            '--port', str(porta), *opcoes], stdout=log, stderr=log)
    try:
        if not pronto(porta):
            sys.exit('o servidor não respondeu; veja lote-mlx-servidor.log')
        chamar(porta, 8)  # aquece: carrega os weights e compila
        t0 = time.perf_counter()
        with ThreadPoolExecutor(len(resp)) as ex:
            res = list(ex.map(lambda n: chamar(porta, n), resp))
        total = time.perf_counter() - t0
    finally:
        srv.terminate()
        srv.wait(timeout=30)
        log.close()
    esperas = sorted(t for t, _ in res)
    tokens = [n for _, n in res]
    p95 = esperas[min(len(esperas) - 1, round(0.95 * (len(esperas) - 1)))]
    return statistics.mean(esperas), p95, total, sum(tokens) / total, tokens


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--modelo')
    cli.add_argument('--porta', type=int, default=8091)
    opt = cli.parse_args()
    modelo = opt.modelo or modelo_padrao()
    resp = tamanhos(16)
    print(f'modelo: {Path(modelo).name} | 16 pedidos ao mesmo tempo | '
          f'tokens de resposta: {" ".join(map(str, resp))}')
    print('servidor | espera média, s | p95, s | tudo pronto, s | tokens por segundo')
    gerados = {}
    for nome, opcoes in MODOS:
        media, p95, total, tps, tokens = medir(modelo, opt.porta, opcoes, resp)
        gerados[nome] = tokens
        print(f'{nome} | {media:.2f} | {p95:.2f} | {total:.2f} | {tps:.0f}')
    for nome, tokens in gerados.items():
        curtos = sum(t < n for t, n in zip(tokens, resp))
        print(f'{nome}: {sum(tokens)} tokens gerados de {sum(resp)} pedidos; '
              f'{curtos} respostas pararam antes do limite')


if __name__ == '__main__':
    main()
