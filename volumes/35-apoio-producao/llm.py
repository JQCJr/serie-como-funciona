"""Servir um modelo de linguagem: o primeiro token, o ritmo dos seguintes e o KV cache.

Uso: python3 llm.py ttft | cache [--device cpu|mps]
Usa o Qwen2.5-0.5B-Instruct do volume 30, que precisa estar no cache.
"""
import argparse
import threading
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

import comum

PERGUNTA = 'Explique em três frases como funciona uma feira de livros.'


def carregar(dispositivo):
    pasta = comum.pasta(comum.TEXTO)
    tok = AutoTokenizer.from_pretrained(pasta)
    modelo = AutoModelForCausalLM.from_pretrained(pasta, dtype=torch.float32)
    modelo = modelo.to(dispositivo).eval()
    mensagens = [{'role': 'user', 'content': PERGUNTA}]
    ids = tok.apply_chat_template(mensagens, add_generation_prompt=True,
                                  return_tensors='pt', return_dict=True).to(dispositivo)
    return tok, modelo, ids


def primeiro(dispositivo, n=48):
    tok, modelo, ids = carregar(dispositivo)
    modelo.generate(**ids, max_new_tokens=2, do_sample=False)            # aquece
    corrente = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=True)
    args = dict(**ids, max_new_tokens=n, min_new_tokens=n, do_sample=False, streamer=corrente)
    t0 = time.perf_counter()
    threading.Thread(target=modelo.generate, kwargs=args).start()
    marcas, partes = [], []
    for pedaco in corrente:                                  # chega um pedaço por vez
        marcas.append(time.perf_counter() - t0)
        partes.append(pedaco)
    tokens = ids['input_ids'].shape[1]
    print(f'pergunta: {tokens} tokens | resposta: {n} tokens | dispositivo {dispositivo}')
    print(f'tempo até o primeiro pedaço de texto: {marcas[0] * 1000:.0f} ms')
    ritmo = (n - 1) / (marcas[-1] - marcas[0])
    print(f'tempo total: {marcas[-1] * 1000:.0f} ms | '
          f'depois do primeiro: {ritmo:.1f} tokens por segundo')
    print('início da resposta:', repr(''.join(partes)[:60]))


def kv(dispositivo, n=48):
    tok, modelo, ids = carregar(dispositivo)
    modelo.generate(**ids, max_new_tokens=2, do_sample=False)
    saidas = {}
    print(f'{n} tokens gerados, sem sorteio | dispositivo {dispositivo}')
    for usa in (True, False):
        comum.esperar(dispositivo)
        t0 = time.perf_counter()
        with torch.no_grad():
            s = modelo.generate(**ids, max_new_tokens=n, min_new_tokens=n, do_sample=False,
                                use_cache=usa)
        comum.esperar(dispositivo)
        saidas[usa] = s
        ms = (time.perf_counter() - t0) * 1000
        print(f"KV cache {'ligado' if usa else 'desligado'} | {ms:.0f} ms")
    print('os mesmos tokens nos dois casos:', torch.equal(saidas[True], saidas[False]))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('ttft', 'cache'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    opt = cli.parse_args()
    d = comum.escolher(opt.dispositivo)
    primeiro(d) if opt.modo == 'ttft' else kv(d)


if __name__ == '__main__':
    main()
