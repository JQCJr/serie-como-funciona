"""Ajuste fino: ensinar o modelo de embeddings a separar as mensagens do público da feira por tema.

Uso: python3 ajuste.py data | centroid | probe | finetune [--device cpu|mps] [--epochs N]
"""
import argparse
import time
from collections import Counter
from pathlib import Path

import torch
from torch import nn

import comum
from embed import Vetores

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / 'modelo-ajustado'


def ler():
    linhas = (AQUI / 'mensagens.tsv').read_text(encoding='utf-8').splitlines()[1:]
    dados = {'treino': [], 'teste': []}
    for linha in linhas:
        conjunto, tema, texto = linha.split('\t')
        dados[conjunto].append((texto, tema))
    temas = sorted({t for _, t in dados['treino']})
    return dados, temas


def acertos(previstos, certos):
    return sum(p == c for p, c in zip(previstos, certos)) / len(certos)


def erros(previstos, dados, temas):
    lista = [f'{t[:34]!r}: {c} -> {temas[p]}' for p, (t, c) in zip(previstos, dados) if temas[p] != c]
    for e in lista:
        print('   erro |', e)


def mostra_dados():
    dados, temas = ler()
    for nome, pares in dados.items():
        n = Counter(t for _, t in pares)
        print(f'{nome}: {len(pares)} mensagens | ' + ' '.join(f'{t} {n[t]}' for t in temas))
    print('exemplo:', dados['teste'][0])


def centroides():
    """Sem treino: o tema cujo vetor médio fica mais perto da mensagem."""
    dados, temas = ler()
    v = Vetores()
    treino = v([t for t, _ in dados['treino']])
    centros = torch.stack([treino[[k for k, (_, c) in enumerate(dados['treino']) if c == t]].mean(dim=0) for t in temas])
    centros = nn.functional.normalize(centros, dim=1)
    previstos = (v([t for t, _ in dados['teste']]) @ centros.T).argmax(dim=1).tolist()
    print(f'centróides, sem treino | acerto no teste {acertos([temas[p] for p in previstos], [c for _, c in dados["teste"]]):.1%}')
    erros(previstos, dados['teste'], temas)


def sonda():
    """O modelo congelado e uma layer linear treinada em cima dos vetores."""
    dados, temas = ler()
    v = Vetores()
    x, xt = v([t for t, _ in dados['treino']]), v([t for t, _ in dados['teste']])
    y = torch.tensor([temas.index(c) for _, c in dados['treino']])
    torch.manual_seed(7)
    cabeca = nn.Linear(384, len(temas))
    otimizador = torch.optim.Adam(cabeca.parameters(), lr=0.01)
    for _ in range(300):
        otimizador.zero_grad()
        nn.functional.cross_entropy(cabeca(x), y).backward()
        otimizador.step()
    with torch.no_grad():
        previstos = cabeca(xt).argmax(dim=1).tolist()
        treino = acertos(cabeca(x).argmax(dim=1).tolist(), y.tolist())
    teste = acertos([temas[p] for p in previstos], [c for _, c in dados['teste']])
    n = sum(p.numel() for p in cabeca.parameters())
    print(f'modelo congelado e layer linear, {n} parâmetros treinados | '
          f'acerto no treino {treino:.1%} | no teste {teste:.1%}')
    erros(previstos, dados['teste'], temas)


def ajusta(dispositivo, epocas):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    dados, temas = ler()
    pasta = comum.pasta(comum.VETOR)
    tok = AutoTokenizer.from_pretrained(pasta)
    torch.manual_seed(7)
    modelo = AutoModelForSequenceClassification.from_pretrained(
        pasta, num_labels=len(temas),
        id2label=dict(enumerate(temas)), label2id={t: k for k, t in enumerate(temas)})
    modelo.to(dispositivo)
    treinaveis = sum(p.numel() for p in modelo.parameters() if p.requires_grad)
    print(f'{type(modelo).__name__} | {treinaveis} parâmetros treináveis | dispositivo {dispositivo}')
    otimizador = torch.optim.AdamW(modelo.parameters(), lr=5e-5)
    textos = [t for t, _ in dados['treino']]
    y = torch.tensor([temas.index(c) for _, c in dados['treino']])
    ordem_g = torch.Generator().manual_seed(7)

    def prever(frases):
        modelo.eval()
        with torch.no_grad():
            lote = tok(frases, padding=True, return_tensors='pt').to(dispositivo)
            return modelo(**lote).logits.argmax(dim=1).cpu().tolist()

    comum.esperar(dispositivo)
    t0 = time.perf_counter()
    for epoca in range(1, epocas + 1):
        modelo.train()
        soma = 0.0
        for idx in torch.randperm(len(textos), generator=ordem_g).split(8):
            lote = tok([textos[i] for i in idx], padding=True, return_tensors='pt').to(dispositivo)
            otimizador.zero_grad()
            saida = modelo(**lote, labels=y[idx].to(dispositivo))     # com labels, o modelo devolve a loss
            saida.loss.backward()
            otimizador.step()
            soma += saida.loss.item() * len(idx)
        if epoca in (1, 2, 4, epocas):
            p = prever([t for t, _ in dados['teste']])
            print(f'epoch {epoca} | loss no treino {soma / len(textos):.4f} | acerto no teste '
                  f'{acertos([temas[k] for k in p], [c for _, c in dados["teste"]]):.1%}')
    comum.esperar(dispositivo)
    print(f'tempo do ajuste: {time.perf_counter() - t0:.1f} s')
    previstos = prever([t for t, _ in dados['teste']])
    erros(previstos, dados['teste'], temas)
    modelo.save_pretrained(SAIDA)
    tok.save_pretrained(SAIDA)
    de_novo = AutoModelForSequenceClassification.from_pretrained(SAIDA).to(dispositivo).eval()
    with torch.no_grad():
        lote = tok([t for t, _ in dados['teste']], padding=True, return_tensors='pt').to(dispositivo)
        iguais = de_novo(**lote).logits.argmax(dim=1).cpu().tolist() == previstos
    arquivos = sorted(f.name for f in SAIDA.iterdir())
    print('gravado em modelo-ajustado:')
    print('  ', ', '.join(arquivos))
    print('as mesmas previsões depois de carregar de novo:', iguais)
    print('a primeira mensagem do teste vira:', de_novo.config.id2label[previstos[0]])


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('data', 'centroid', 'probe', 'finetune'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    cli.add_argument('--epochs', dest='epocas', type=int, default=8)
    opt = cli.parse_args()
    if opt.modo == 'finetune':
        ajusta(comum.escolher(opt.dispositivo), opt.epocas)
    else:
        {'data': mostra_dados, 'centroid': centroides, 'probe': sonda}[opt.modo]()


if __name__ == '__main__':
    main()
