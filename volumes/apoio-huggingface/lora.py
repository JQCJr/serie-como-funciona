"""LoRA: ajustar um modelo mudando poucas matrizes pequenas, em vez de todos os weights.

Uso: python3 lora.py count | zero | train [--rank R] [--device cpu|mps] | ranks | choose | merge | peft | teach [--device cpu|mps]
"""
import argparse
import math
import time
from pathlib import Path

import torch
from torch import nn

import comum
from ajuste import acertos, erros, ler

AQUI = Path(__file__).resolve().parent


class LoRALinear(nn.Module):
    """Uma layer linear congelada, mais a correção B·A, de posto r, que é a única parte treinada."""

    def __init__(self, base, r=8, alpha=16):
        super().__init__()
        self.base = base
        for p in base.parameters():
            p.requires_grad_(False)
        self.A = nn.Parameter(torch.empty(r, base.in_features))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))     # o mesmo sorteio de uma nn.Linear
        self.B = nn.Parameter(torch.zeros(base.out_features, r))   # B = 0: no começo, nada muda
        self.escala = alpha / r

    def forward(self, x):
        return self.base(x) + (x @ self.A.T @ self.B.T) * self.escala

    def fundir(self):
        """Uma nn.Linear comum com W + escala · B·A: a mesma conta, sem custo extra no uso."""
        tem_vies = self.base.bias is not None
        nova = nn.Linear(self.base.in_features, self.base.out_features, bias=tem_vies)
        with torch.no_grad():
            nova.weight.copy_(self.base.weight + self.escala * self.B @ self.A)
            if tem_vies:
                nova.bias.copy_(self.base.bias)
        return nova


class Classificador(nn.Module):
    """O MiniLM, a média dos tokens normalizada (a da página do pool) e uma layer linear de saída."""

    def __init__(self, temas):
        super().__init__()
        from transformers import AutoModel
        self.encoder = AutoModel.from_pretrained(comum.pasta(comum.VETOR))
        self.saida = nn.Linear(384, len(temas))

    def forward(self, input_ids, attention_mask, **_):
        h = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        mascara = attention_mask.unsqueeze(-1).float()
        v = nn.functional.normalize((h * mascara).sum(dim=1) / mascara.sum(dim=1), dim=1)
        return self.saida(v) * 20                  # vetores de comprimento 1: o 20 amplia os logits


def aplicar(modelo, r, alvos=('query', 'value')):
    """Congela o MiniLM e troca as layers query e value de cada bloco por versões com LoRA."""
    for p in modelo.encoder.parameters():
        p.requires_grad_(False)
    if r:
        for bloco in modelo.encoder.encoder.layer:
            for nome in alvos:
                setattr(bloco.attention.self, nome, LoRALinear(getattr(bloco.attention.self, nome), r))
    return modelo


def treinaveis(modelo):
    return sum(p.numel() for p in modelo.parameters() if p.requires_grad)


def conta():
    d = 384
    print(f'uma layer query do MiniLM: weight {d} × {d} = {d * d} números')
    print('posto r | A (r × 384) + B (384 × r) | fração da layer')
    for r in (1, 4, 8, 16, 64):
        n = r * d + d * r
        print(f'{r} | {n} | {n / (d * d):.1%}')
    dados, temas = ler()
    torch.manual_seed(7)
    m = Classificador(temas)
    total = sum(p.numel() for p in m.parameters())
    aplicar(m, 8)
    print(f'no modelo todo, com r = 8 em query e value dos 12 blocos: {treinaveis(m)} treináveis de {total}'
          f' ({treinaveis(m) / total:.2%})')


def zero():
    from transformers import AutoTokenizer
    dados, temas = ler()
    tok = AutoTokenizer.from_pretrained(comum.pasta(comum.VETOR))
    torch.manual_seed(7)
    m = Classificador(temas).eval()
    lote = tok([t for t, _ in dados['teste'][:4]], padding=True, return_tensors='pt')
    with torch.no_grad():
        antes = m(**lote)
        aplicar(m, 8)
        depois = m(**lote)
    q = m.encoder.encoder.layer[0].attention.self.query
    print(f'LoRA na layer query do bloco 0: A {tuple(q.A.shape)}, B {tuple(q.B.shape)}, B todo zero: {bool((q.B == 0).all())}')
    print(f'logits antes e depois de pôr o LoRA: maior diferença {(antes - depois).abs().max().item():.1e}')


def treinar(dispositivo=torch.device('cpu'), r=8, epocas=8, lr=2e-3, mostrar=True, dados=None):
    from transformers import AutoTokenizer
    lidos, temas = ler()
    dados = dados or lidos
    tok = AutoTokenizer.from_pretrained(comum.pasta(comum.VETOR))
    torch.manual_seed(7)
    m = aplicar(Classificador(temas), r).to(dispositivo)
    otimizador = torch.optim.AdamW([p for p in m.parameters() if p.requires_grad], lr=lr)
    textos = [t for t, _ in dados['treino']]
    y = torch.tensor([temas.index(c) for _, c in dados['treino']])
    ordem_g = torch.Generator().manual_seed(7)

    def prever():
        m.eval()
        with torch.no_grad():
            lote = tok([t for t, _ in dados['teste']], padding=True, return_tensors='pt').to(dispositivo)
            return m(**lote).argmax(dim=1).cpu().tolist()

    if mostrar:
        print(f'LoRA com r = {r} | {treinaveis(m)} parâmetros treináveis | dispositivo {dispositivo}')
    comum.esperar(dispositivo)
    t0 = time.perf_counter()
    for epoca in range(1, epocas + 1):
        m.train()
        soma = 0.0
        for idx in torch.randperm(len(textos), generator=ordem_g).split(8):
            lote = tok([textos[i] for i in idx], padding=True, return_tensors='pt').to(dispositivo)
            otimizador.zero_grad()
            perda = nn.functional.cross_entropy(m(**lote), y[idx].to(dispositivo))
            perda.backward()
            otimizador.step()
            soma += perda.item() * len(idx)
        if mostrar and epoca in (1, 2, 4, epocas):
            p = prever()
            print(f'epoch {epoca} | loss no treino {soma / len(textos):.4f} | acerto no teste '
                  f'{acertos([temas[k] for k in p], [c for _, c in dados["teste"]]):.1%}')
    comum.esperar(dispositivo)
    seg = time.perf_counter() - t0
    previstos = prever()
    acerto = acertos([temas[k] for k in previstos], [c for _, c in dados['teste']])
    if mostrar:
        print(f'tempo do ajuste: {seg:.1f} s')
        erros(previstos, dados['teste'], temas)
        adaptador = {k: v for k, v in m.state_dict().items() if k.endswith(('.A', '.B')) or k.startswith('saida')}
        caminho = AQUI / 'adaptador.pt'
        torch.save(adaptador, caminho)
        print(f'adaptador gravado: {len(adaptador)} tensores, {caminho.stat().st_size / 1e6:.2f} MB '
              f'| o modelo inteiro ocupa 470.6 MB')
    return m, tok, acerto, seg


def postos():
    print('posto r | parâmetros treináveis | acerto no teste depois de 8 epochs')
    for r in (0, 1, 2, 4, 8, 16):
        m, _, acerto, _ = treinar(r=r, mostrar=False)
        print(f'{r} | {treinaveis(m)} | {acerto:.1%}')


def separar_validacao(dados, temas, por_tema=2):
    """Tira do treino as duas primeiras mensagens de cada tema: a validação."""
    validacao, resto = [], []
    for texto, tema in dados['treino']:
        ja = sum(c == tema for _, c in validacao)
        (validacao if ja < por_tema else resto).append((texto, tema))
    return {'treino': resto, 'teste': validacao}


def escolher_na_validacao():
    """Escolhe posto e epochs na validação; treina nas 54 e abre o teste uma vez."""
    dados, temas = ler()
    val = separar_validacao(dados, temas)
    print(f"treino {len(val['treino'])} | validação {len(val['teste'])} | "
          f"teste {len(dados['teste'])}, fechado")
    print('posto r | epochs | acerto na validação')
    notas = []
    for r in (0, 2, 8):
        for epocas in (2, 4, 8):
            _, _, acerto, _ = treinar(r=r, epocas=epocas, mostrar=False, dados=val)
            notas.append((acerto, -r, -epocas))
            print(f'{r} | {epocas} | {acerto:.1%}')
    acerto, r, epocas = max(notas)  # no empate, o menor posto e menos epochs
    r, epocas = -r, -epocas
    _, _, final, _ = treinar(r=r, epocas=epocas, mostrar=False)
    n = len(dados['teste'])
    print(f'escolhido: r = {r}, {epocas} epochs | treinado nas 54 | '
          f'acerto no teste, aberto uma vez: {round(final * n)} de {n}')


def funde():
    dados, temas = ler()
    m, tok, _, _ = treinar(mostrar=False)
    m.eval()
    lote = tok([t for t, _ in dados['teste']], padding=True, return_tensors='pt')
    with torch.no_grad():
        com_lora = m(**lote)
        q = m.encoder.encoder.layer[0].attention.self.query
        delta = q.escala * q.B @ q.A
        print(f'bloco 0, query: B·A tem shape {tuple(delta.shape)} e posto {torch.linalg.matrix_rank(delta).item()}')
        for bloco in m.encoder.encoder.layer:
            for nome in ('query', 'value'):
                setattr(bloco.attention.self, nome, getattr(bloco.attention.self, nome).fundir())
        fundido = m(**lote)
    print(f'depois de fundir, cada query e value voltou a ser uma nn.Linear: '
          f'{type(m.encoder.encoder.layer[0].attention.self.query).__name__}')
    print(f'logits com LoRA e fundido: maior diferença {(com_lora - fundido).abs().max().item():.1e} | '
          f'mesmas classes: {torch.equal(com_lora.argmax(dim=1), fundido.argmax(dim=1))}')


def com_peft():
    try:
        from peft import LoraConfig, get_peft_model
    except ImportError:
        print('peft não instalado. Instale com: python3 -m pip install peft')
        return
    from transformers import AutoModel
    torch.manual_seed(7)
    base = AutoModel.from_pretrained(comum.pasta(comum.VETOR))
    cfg = LoraConfig(r=8, lora_alpha=16, target_modules=['query', 'value'], lora_dropout=0.0)
    pm = get_peft_model(base, cfg)
    n_peft = sum(p.numel() for p in pm.parameters() if p.requires_grad)
    dados, temas = ler()
    manual = aplicar(Classificador(temas), 8)
    n_mao = sum(p.numel() for p in manual.encoder.parameters() if p.requires_grad)
    print(f'LoRA no MiniLM, r = 8, query e value: peft {n_peft} parâmetros treináveis | à mão {n_mao}')
    q = pm.base_model.model.encoder.layer[0].attention.self.query
    print('a query do bloco 0 no peft:', type(q).__name__, '| A', tuple(q.lora_A['default'].weight.shape),
          '| B', tuple(q.lora_B['default'].weight.shape), '| B todo zero:', bool((q.lora_B['default'].weight == 0).all()))
    print('escala alpha / r: peft', q.scaling['default'], '| à mão', manual.encoder.encoder.layer[0].attention.self.query.escala)


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('count', 'zero', 'train', 'ranks', 'choose', 'merge', 'peft'))
    cli.add_argument('--rank', dest='r', type=int, default=8)
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    opt = cli.parse_args()
    if opt.modo == 'train':
        treinar(comum.escolher(opt.dispositivo), opt.r)
    else:
        {'count': conta, 'zero': zero, 'ranks': postos, 'choose': escolher_na_validacao, 'merge': funde, 'peft': com_peft}[opt.modo]()


if __name__ == '__main__':
    main()
