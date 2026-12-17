"""Etapa 8 · O ajuste por recompensa verificável: GRPO, com uma recompensa que um
programa confere.

Uso: python3 grpo.py probe | train [--steps 120]
"""

import argparse
import csv
import random

import torch
from torch.nn import functional as F

from bpe import Tokenizer
from comum import RAIZ, semear
from gerar import gerar
from gpt import CONFIG
from instrucao import exemplos, responder
from treinar import carregar

GRUPO = 8  # respostas sorteadas por pergunta
POR_PASSO = 6  # perguntas por passo
BETA = 0.02  # peso da distância ao modelo de referência


def perguntas_rl():
    """As 48 perguntas do ajuste: outras palavras para as 24 regras, duas por
    regra, sem repetir as do treino nem as do teste."""
    linhas = csv.DictReader(
        open(RAIZ / 'recompensa.tsv', encoding='utf-8'), delimiter='\t'
    )
    return [dict(pergunta=r['pergunta'], confere=f'({r["regra"]})') for r in linhas]


def recompensa(resposta, e):
    """1 se a resposta cita o código da regra certa; 0 se não. Um programa
    confere: nenhuma pessoa, nenhum outro modelo."""
    return 1.0 if e['confere'] in resposta else 0.0


def sortear(modelo, tok, e, gerador):
    prompt = '<|pergunta|>' + e['pergunta'] + '<|resposta|>'
    return [
        gerar(modelo, tok, prompt, maximo=40, temp=0.7, top_k=10, gerador=gerador)
        for _ in range(GRUPO)
    ]


def logp(modelo, tok, pergunta, respostas):
    """Log da probabilidade de cada token das respostas, e a máscara que marca os
    tokens que são resposta."""
    seqs = []
    for r in respostas:
        p = tok.codificar('<|pergunta|>' + pergunta + '<|resposta|>')
        a = tok.codificar(r + '<|fim|>')
        seqs.append((p + a, [0] * len(p) + [1] * len(a)))
    t = max(len(s) for s, _ in seqs)
    fim = tok.especial['<|fim|>']
    x = torch.tensor([s[:-1] + [fim] * (t - len(s)) for s, _ in seqs])
    y = torch.tensor([s[1:] + [fim] * (t - len(s)) for s, _ in seqs])
    w = torch.tensor([m[1:] + [0] * (t - len(m)) for _, m in seqs]).float()
    logits, _ = modelo(x)
    lp = F.log_softmax(logits, dim=-1).gather(-1, y.unsqueeze(-1)).squeeze(-1)
    return lp, w


def medir(modelo, tok, lista, gerador):
    """Acertos sem sorteio, e em quantas perguntas ao menos uma de oito respostas
    sorteadas acerta."""
    gulosas = sum(recompensa(responder(modelo, tok, e['pergunta']), e) for e in lista)
    alguma = sum(
        any(recompensa(r, e) for r in sortear(modelo, tok, e, gerador)) for e in lista
    )
    return int(gulosas), int(alguma)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['probe', 'train'])
    ap.add_argument('--steps', type=int, default=120)
    a = ap.parse_args()
    semear()
    tok = Tokenizer.carregar()
    rl = perguntas_rl()
    teste = [e for e in exemplos() if e['grupo'] == 'regra' and e['uso'] == 'teste']
    referencia = carregar('modelo-instrucao.pt')
    g = torch.Generator().manual_seed(7)
    if a.mode == 'probe':
        # a primeira pergunta em que o grupo tem acertos e erros
        for e in rl:
            rs = sortear(referencia, tok, e, g)
            rec = [recompensa(r, e) for r in rs]
            media = sum(rec) / len(rec)
            if 0 < media < 1:
                break
        t = torch.tensor(rec)
        vant = (t - t.mean()) / (t.std() + 1e-6)
        print(f'pergunta | {e["pergunta"]} | regra certa {e["confere"]}')
        print('recompensa | vantagem | fim da resposta')
        for r, x, v in zip(rs, rec, vant):
            print(f'{x:.0f} | {v:+.2f} | …{r[-48:].replace(chr(0xfffd), "?")}')
        print(f'média do grupo | {media:.2f} | acima dela, a resposta sobe')
        return
    politica = carregar('modelo-instrucao.pt')
    antes = [medir(referencia, tok, c, g) for c in (rl, teste)]
    politica.train()
    otim = torch.optim.AdamW(politica.parameters(), lr=5e-5)
    sorteio = random.Random(4)
    com_sinal = 0
    print('passo | recompensa média | grupos com sinal')
    for passo in range(1, a.steps + 1):
        perda = 0.0
        soma = sinal = 0
        for e in sorteio.sample(rl, POR_PASSO):
            politica.eval()
            rs = sortear(politica, tok, e, g)
            politica.train()
            rec = torch.tensor([recompensa(r, e) for r in rs])
            soma += rec.mean().item()
            if rec.std() == 0:  # todas iguais: o grupo não ensina nada
                continue
            sinal += 1
            vant = (rec - rec.mean()) / (rec.std() + 1e-6)  # a vantagem
            lp, w = logp(politica, tok, e['pergunta'], rs)
            with torch.no_grad():
                lp_ref, _ = logp(referencia, tok, e['pergunta'], rs)
            # cada token da resposta recebe a vantagem da resposta inteira
            ganho = (vant.unsqueeze(1) * lp * w).sum(1) / w.sum(1)
            # quanto a política se afastou da referência, token a token
            d = lp_ref - lp
            kl = ((torch.exp(d) - d - 1) * w).sum(1) / w.sum(1)
            perda = perda + (-ganho + BETA * kl).mean()
        com_sinal += sinal
        if sinal:
            otim.zero_grad()
            perda.backward()
            torch.nn.utils.clip_grad_norm_(politica.parameters(), 1.0)
            otim.step()
        if passo == 1 or passo % 10 == 0:
            print(f'{passo} | {soma / POR_PASSO:.2f} | {sinal} de {POR_PASSO}')
    politica.eval()
    torch.save(
        {'config': CONFIG, 'pesos': politica.state_dict()},
        RAIZ / 'modelo-recompensa.pt',
    )
    print(f'grupos com acertos e erros | {com_sinal} de {a.steps * POR_PASSO}')
    print('gravado | modelo-recompensa.pt')
    print('perguntas | instrução: sem sorteio, alguma de 8 | recompensa: idem')
    for nome, c, (a0, b0) in (
        ('ajuste (48)', rl, antes[0]),
        ('teste (24)', teste, antes[1]),
    ):
        a1, b1 = medir(politica, tok, c, g)
        print(f'{nome} | {a0}, {b0} | {a1}, {b1}')


if __name__ == '__main__':
    main()
