"""Etapa 4 · O pré-treino: prever o próximo token do corpus, batch após batch.

Uso: python3 treinar.py [--steps 1500] [--data treino.txt] [--out modelo-base.pt]
[--device cpu|mps] [--time]
"""

import argparse
import math
import time

import torch

from bpe import Tokenizer
from comum import CORPUS, RAIZ, dispositivo, exigir, semear
from gpt import CONFIG, criar


def codificar(tok, nome):
    """Os documentos do arquivo, um após o outro, separados pelo token <|fim|>."""
    exigir(CORPUS / nome, 'python3 corpus.py split')
    docs = (CORPUS / nome).read_text(encoding='utf-8').strip().split('\n\n')
    ids = []
    for d in docs:
        ids += tok.codificar(d) + [tok.especial['<|fim|>']]
    return torch.tensor(ids)


def lote(dados, tamanho, gerador, dev):
    t = CONFIG['contexto']
    inicio = torch.randint(0, len(dados) - t - 1, (tamanho,), generator=gerador)
    x = torch.stack([dados[i : i + t] for i in inicio])
    # o alvo é o mesmo trecho, um token adiante
    y = torch.stack([dados[i + 1 : i + t + 1] for i in inicio])
    return x.to(dev), y.to(dev)


@torch.no_grad()
def avaliar(modelo, dados, dev):
    """Loss média em todo o arquivo, em janelas que não se sobrepõem."""
    t = CONFIG['contexto']
    n = (len(dados) - 1) // t
    x = dados[: n * t].view(n, t).to(dev)
    y = dados[1 : n * t + 1].view(n, t).to(dev)
    modelo.eval()
    _, perda = modelo(x, y)
    modelo.train()
    return perda.item()


def taxa(passo, total, maxima=3e-3, aquecer=100):
    """Sobe por 100 passos e desce em cosseno até um décimo do máximo."""
    if passo < aquecer:
        return maxima * (passo + 1) / aquecer
    fracao = (passo - aquecer) / max(1, total - aquecer)
    return maxima * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * fracao)))


def treinar(passos, arquivo, saida, dev, mostrar=True, cronometro=False):
    semear()
    inicio = time.perf_counter()
    tok = Tokenizer.carregar()
    treino, validacao = codificar(tok, arquivo), codificar(tok, 'validacao.txt')
    modelo = criar().to(dev)
    otim = torch.optim.AdamW(
        modelo.parameters(), lr=taxa(0, passos), weight_decay=0.1
    )
    gerador = torch.Generator().manual_seed(7)
    if mostrar:
        print(
            f'tokens de treino {len(treino)} | de validação {len(validacao)} | '
            f'batch 16 x {CONFIG["contexto"]}'
        )
        print(
            'passo | loss de treino | loss de validação | perplexidade de validação'
        )
    soma, conta = 0.0, 0
    melhor = (float('inf'), 0, None)
    for passo in range(1, passos + 1):
        for g in otim.param_groups:
            g['lr'] = taxa(passo - 1, passos)
        x, y = lote(treino, 16, gerador, dev)
        _, perda = modelo(x, y)
        otim.zero_grad()
        perda.backward()
        torch.nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)
        otim.step()
        soma, conta = soma + perda.item(), conta + 1
        if passo == 1 or passo % 250 == 0:
            v = avaliar(modelo, validacao, dev)
            if v < melhor[0]:  # guarda o ponto com a menor loss de validação
                copia = {k: t.clone() for k, t in modelo.state_dict().items()}
                melhor = (v, passo, copia)
            if mostrar:
                print(f'{passo} | {soma / conta:.3f} | {v:.3f} | {math.exp(v):.1f}')
            soma, conta = 0.0, 0
    modelo.load_state_dict(melhor[2])
    torch.save(
        {'config': CONFIG, 'pesos': modelo.state_dict(), 'passo': melhor[1]},
        RAIZ / saida,
    )
    if mostrar:
        print(
            f'gravado | {saida}, com os pesos do passo {melhor[1]}, o de menor '
            f'loss de validação'
        )
    if (
        cronometro
    # o tempo muda de uma máquina e de uma execução para outra: fica fora da
    # conferência
    ):
        print(f'tempo | {time.perf_counter() - inicio:.0f} s em {dev.type}')
    return modelo


def carregar(nome, dev=torch.device('cpu')):
    exigir(
        RAIZ / nome,
        'python3 treinar.py'
        + ('' if nome == 'modelo-base.pt' else ' (e os ajustes)'),
    )
    estado = torch.load(RAIZ / nome, map_location=dev)
    modelo = criar().to(dev)
    modelo.load_state_dict(estado['pesos'])
    modelo.eval()
    return modelo


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--steps', type=int, default=1500)
    ap.add_argument('--data', default='treino.txt')
    ap.add_argument('--out', default='modelo-base.pt')
    ap.add_argument('--device', default='cpu', choices=['cpu', 'mps'])
    ap.add_argument(
        '--time', action='store_true', help='mostra quanto o treino levou'
    )
    a = ap.parse_args()
    treinar(a.steps, a.data, a.out, dispositivo(a.device), cronometro=a.time)
