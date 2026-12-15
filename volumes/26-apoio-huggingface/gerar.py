"""Um modelo de linguagem pequeno: o próximo token, a geração passo a passo, o sorteio e a velocidade.

Uso: python3 gerar.py next | greedy | sample [--temperature T] | answer | speed [--device cpu|mps] [--dtype float32|float16|bfloat16]
"""
import argparse
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import comum

INICIO = 'A feira de livros abre de segunda a'
TIPOS = {'float32': torch.float32, 'float16': torch.float16, 'bfloat16': torch.bfloat16}


def carregar(dispositivo='cpu', dtype=torch.float32):
    pasta = comum.pasta(comum.TEXTO)
    tok = AutoTokenizer.from_pretrained(pasta)
    modelo = AutoModelForCausalLM.from_pretrained(pasta, dtype=dtype).to(dispositivo).eval()
    return tok, modelo


def proximo():
    tok, modelo = carregar()
    ids = tok(INICIO, return_tensors='pt')['input_ids']
    with torch.no_grad():
        logits = modelo(ids).logits                 # (1, tokens, vocabulário)
    print(f'texto: "{INICIO}" | {ids.shape[1]} tokens | logits com shape {tuple(logits.shape)}')
    p = torch.softmax(logits[0, -1], dim=-1)          # só a última posição prevê o token seguinte
    print('os 5 tokens mais prováveis depois do texto:')
    for prob, i in zip(*torch.topk(p, 5)):
        print(f'   {tok.decode([int(i)])!r:12s} {prob.item():.4f}')
    print(f'soma das 151 mil probabilidades: {p.sum().item():.4f}')


def guloso(n=12):
    tok, modelo = carregar()
    ids = tok(INICIO, return_tensors='pt')['input_ids']
    manual = ids
    with torch.no_grad():
        for _ in range(n):                            # escolher o mais provável e pôr no fim, n vezes
            seguinte = modelo(manual).logits[0, -1].argmax()
            manual = torch.cat([manual, seguinte.view(1, 1)], dim=1)
        padrao = modelo.generate(ids, max_new_tokens=n, do_sample=False)
        sem_pena = modelo.generate(ids, max_new_tokens=n, do_sample=False, repetition_penalty=1.0)
    c = modelo.generation_config
    print(f'generation_config do repositório: do_sample {c.do_sample} | temperature {c.temperature}')
    print(f'   top_p {c.top_p} | top_k {c.top_k} | repetition_penalty {c.repetition_penalty}')
    print('à mão, com argmax          :', repr(tok.decode(manual[0, ids.shape[1]:])))
    print('generate, do_sample=False  :', repr(tok.decode(padrao[0, ids.shape[1]:])))
    print('e repetition_penalty=1.0   :', repr(tok.decode(sem_pena[0, ids.shape[1]:])))
    print(f'mão = generate: {torch.equal(manual, padrao)} | mão = generate sem penalidade: {torch.equal(manual, sem_pena)}')


def sorteio(temperatura=0.8):
    tok, modelo = carregar()
    ids = tok(INICIO, return_tensors='pt')['input_ids']
    print(f'do_sample=True, temperature={temperatura}, top_p=0.9, 10 tokens')
    for semente in (1, 2, 3, 1):
        torch.manual_seed(semente)
        with torch.no_grad():
            saida = modelo.generate(ids, max_new_tokens=10, do_sample=True, temperature=temperatura, top_p=0.9)
        print(f'semente {semente}: {tok.decode(saida[0, ids.shape[1]:])!r}')


REGRAS = ('A feira abre de segunda a sábado, das 10h às 18h. Aos domingos a feira não abre. '
          'Os livros reservados podem ser retirados na banca até sexta-feira, às 18h.')


def resposta():
    tok, modelo = carregar()
    for pergunta in ('A feira abre no domingo?', 'Até que dia posso retirar um livro reservado?'):
        mensagens = [{'role': 'system', 'content': 'Responda em uma frase, só com base neste regulamento: ' + REGRAS},
                     {'role': 'user', 'content': pergunta}]
        ids = tok.apply_chat_template(mensagens, add_generation_prompt=True, return_tensors='pt', return_dict=True)
        with torch.no_grad():
            saida = modelo.generate(**ids, max_new_tokens=80, do_sample=False)
        print('pergunta:', pergunta)
        print('resposta:', tok.decode(saida[0, ids['input_ids'].shape[1]:], skip_special_tokens=True).strip())


def velocidade(dispositivo, dtype, n=64):
    tok, modelo = carregar(dispositivo, TIPOS[dtype])
    ids = tok(INICIO, return_tensors='pt')['input_ids'].to(dispositivo)
    with torch.no_grad():
        modelo.generate(ids, max_new_tokens=4, do_sample=False)     # aquece
        comum.esperar(dispositivo)
        t0 = time.perf_counter()
        saida = modelo.generate(ids, max_new_tokens=n, min_new_tokens=n, do_sample=False)
        comum.esperar(dispositivo)
        seg = time.perf_counter() - t0
    bytes_ = sum(p.numel() * p.element_size() for p in modelo.parameters())
    print(f'dispositivo {dispositivo} | {dtype} | weights ocupam {bytes_ / 1e9:.2f} GB | '
          f'{n} tokens em {seg:.2f} s | {n / seg:.1f} tokens por segundo')
    print('início do texto gerado:', repr(tok.decode(saida[0, ids.shape[1]:ids.shape[1] + 8])))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('next', 'greedy', 'sample', 'answer', 'speed'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    cli.add_argument('--dtype', choices=tuple(TIPOS), default='float32')
    cli.add_argument('--temperature', dest='temperatura', type=float, default=0.8)
    opt = cli.parse_args()
    if opt.modo == 'speed':
        velocidade(comum.escolher(opt.dispositivo), opt.dtype)
    elif opt.modo == 'sample':
        sorteio(opt.temperatura)
    else:
        {'next': proximo, 'greedy': guloso, 'answer': resposta}[opt.modo]()


if __name__ == '__main__':
    main()
