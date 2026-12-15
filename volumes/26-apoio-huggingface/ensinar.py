"""LoRA no modelo de linguagem: ensinar o Qwen a responder pelo regulamento, com 24 exemplos.

Uso: python3 ensinar.py [--device cpu|mps] [--epochs N] [--lr L]
As perguntas de teste são sobre as regras 1 e 3, que não aparecem no treino.
"""
import argparse
import textwrap
import time
from pathlib import Path

import torch

import comum
from gerar import REGRAS, carregar
from lora import LoRALinear

AQUI = Path(__file__).resolve().parent
INSTRUCAO = 'Responda em uma frase, só com base neste regulamento: '
TESTE = ['A feira abre no domingo?', 'Até que dia posso retirar um livro reservado?',
         'A feira abre às 9h?', 'Preciso do comprovante para retirar a reserva?']


def exemplos():
    from acervo import ler_acervo
    texto = {t['id']: t['texto'] for t in ler_acervo()}
    linhas = (AQUI / 'regras_qa.tsv').read_text(encoding='utf-8').splitlines()[1:]
    return [(texto[r], p, resp) for r, p, resp in (l.split('\t') for l in linhas)]


def conversa(regra, pergunta, resposta=None):
    m = [{'role': 'system', 'content': INSTRUCAO + regra}, {'role': 'user', 'content': pergunta}]
    return m + ([{'role': 'assistant', 'content': resposta}] if resposta else [])


def responder(tok, modelo, dispositivo):
    modelo.eval()
    for pergunta in TESTE:
        ids = tok.apply_chat_template(conversa(REGRAS, pergunta), add_generation_prompt=True,
                                      return_tensors='pt', return_dict=True).to(dispositivo)
        with torch.no_grad():
            saida = modelo.generate(**ids, max_new_tokens=40, do_sample=False)
        texto = tok.decode(saida[0, ids['input_ids'].shape[1]:], skip_special_tokens=True).strip()
        print(f'   {pergunta}')
        print(textwrap.fill(' '.join(texto.split()), 72, initial_indent='      -> ', subsequent_indent='         '))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    cli.add_argument('--epochs', dest='epocas', type=int, default=4)
    cli.add_argument('--lr', type=float, default=3e-4)
    opt = cli.parse_args()
    dispositivo = comum.escolher(opt.dispositivo)
    tok, modelo = carregar(dispositivo)
    print('antes do LoRA, com o regulamento das regras 1 e 3 na instrução:')
    responder(tok, modelo, dispositivo)

    torch.manual_seed(7)
    for p in modelo.parameters():
        p.requires_grad_(False)
    for camada in modelo.model.layers:                       # LoRA nas projeções q e v da atenção
        camada.self_attn.q_proj = LoRALinear(camada.self_attn.q_proj, r=8).to(dispositivo)
        camada.self_attn.v_proj = LoRALinear(camada.self_attn.v_proj, r=8).to(dispositivo)
    treino = [p for p in modelo.parameters() if p.requires_grad]
    total = sum(p.numel() for p in modelo.parameters())
    print(f'LoRA com r = 8: {sum(p.numel() for p in treino)} parâmetros treináveis de {total}')

    lotes = []
    for regra, pergunta, resposta in exemplos():
        tudo = tok.apply_chat_template(conversa(regra, pergunta, resposta), return_tensors='pt',
                                       return_dict=True)['input_ids']
        n = tok.apply_chat_template(conversa(regra, pergunta), add_generation_prompt=True,
                                    return_tensors='pt', return_dict=True)['input_ids'].shape[1]
        alvo = tudo.clone()
        alvo[:, :n] = -100                                   # a loss conta só a resposta
        lotes.append((tudo.to(dispositivo), alvo.to(dispositivo)))
    otimizador = torch.optim.AdamW(treino, lr=opt.lr)
    ordem_g = torch.Generator().manual_seed(7)
    comum.esperar(dispositivo)
    t0 = time.perf_counter()
    for epoca in range(1, opt.epocas + 1):
        modelo.train()
        soma = 0.0
        for k in torch.randperm(len(lotes), generator=ordem_g).tolist():
            ids, alvo = lotes[k]
            otimizador.zero_grad()
            perda = modelo(input_ids=ids, labels=alvo).loss
            perda.backward()
            otimizador.step()
            soma += perda.item()
        print(f'epoch {epoca} | loss média nas respostas {soma / len(lotes):.4f}')
    comum.esperar(dispositivo)
    print(f'tempo do ajuste: {time.perf_counter() - t0:.1f} s, {len(lotes)} exemplos')
    print('depois do LoRA, as mesmas perguntas:')
    responder(tok, modelo, dispositivo)


if __name__ == '__main__':
    main()
