"""O GRPO com uma recompensa aritmética: somas de dois números, conferidas por um
programa, em várias sementes.

Uso: python3 extras/grpo_contas.py uma [--semente 0] | sementes [--n 5]
Um GPT pequeno, da mesma classe do volume, aprende primeiro com poucos exemplos
(ajuste supervisionado) e depois só com a recompensa: 1 se a soma está certa, 0 se
não. Nenhuma resposta certa é mostrada na segunda fase. O controle repete o GRPO com as
mesmas notas embaralhadas entre as respostas: mesmo treino, sem o sinal de acerto.
"""

import argparse
import random
import sys
from pathlib import Path

import torch
from torch.nn import functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from comum import semear  # noqa: E402
from gpt import GPT  # noqa: E402

SIMBOLOS = '0123456789+='
TAM = dict(vocab=len(SIMBOLOS), contexto=8, dim=48, heads=4, blocos=2)
PASSOS_SFT, PASSOS_RL = 100, 150
GRUPO, POR_PASSO, BETA = 8, 16, 0.02


def cod(texto):
    return [SIMBOLOS.index(c) for c in texto]


def pergunta(a, b):
    return f'{a:02d}+{b:02d}='  # sempre 6 símbolos; a resposta, sempre 2 dígitos


def dados(semente):
    """As 2.500 somas de 00+00 a 49+49, em três partes que não se cruzam."""
    pares = [(a, b) for a in range(50) for b in range(50)]
    random.Random(100 + semente).shuffle(pares)
    return pares[:300], pares[300:2000], pares[2000:]  # exemplos, só perguntas, teste


def recompensa(resposta, a, b):
    """1 se os dois dígitos são a soma; 0 se não. Um programa confere."""
    return 1.0 if resposta == f'{a + b:02d}' else 0.0


def responder(modelo, pares, temp=0.0, vezes=1, gerador=None):
    """Os dois dígitos de cada resposta, vezes por par, de uma vez."""
    x = torch.tensor([cod(pergunta(a, b)) for a, b in pares for _ in range(vezes)])
    with torch.no_grad():
        for _ in range(2):
            logits = modelo(x)[0][:, -1, :10]  # só dígitos podem vir depois do =
            if temp == 0:
                prox = logits.argmax(-1, keepdim=True)
            else:
                prox = torch.multinomial(F.softmax(logits / temp, -1), 1, generator=gerador)
            x = torch.cat([x, prox], 1)
    return [''.join(SIMBOLOS[i] for i in linha[-2:]) for linha in x.tolist()]


def acerto(modelo, pares, gerador):
    """Acertos sem sorteio, e em quantas somas ao menos uma de oito respostas
    sorteadas acerta."""
    gul = responder(modelo, pares)
    g = sum(recompensa(r, a, b) for r, (a, b) in zip(gul, pares))
    sort = responder(modelo, pares, temp=1.0, vezes=GRUPO, gerador=gerador)
    alguma = sum(
        any(recompensa(sort[i * GRUPO + j], a, b) for j in range(GRUPO))
        for i, (a, b) in enumerate(pares)
    )
    return g / len(pares), alguma / len(pares)


def logp(modelo, pares, respostas):
    """Log da probabilidade dos dois dígitos de cada resposta."""
    seq = torch.tensor([cod(pergunta(a, b) + r) for (a, b), r in zip(pares, respostas)])
    logits = modelo(seq[:, :-1])[0][:, -2:, :]
    return F.log_softmax(logits, -1).gather(-1, seq[:, -2:].unsqueeze(-1)).squeeze(-1)


def supervisionado(modelo, exemplos):
    otim = torch.optim.AdamW(modelo.parameters(), lr=3e-3)
    for _ in range(PASSOS_SFT):
        lote = random.sample(exemplos, 64)
        seq = torch.tensor([cod(pergunta(a, b) + f'{a + b:02d}') for a, b in lote])
        logits = modelo(seq[:, :-1])[0][:, -2:, :]
        perda = F.cross_entropy(logits.reshape(-1, TAM['vocab']), seq[:, -2:].reshape(-1))
        otim.zero_grad()
        perda.backward()
        otim.step()


def grpo(politica, referencia, perguntas, gerador, mostrar=False, embaralhar=False):
    otim = torch.optim.AdamW(politica.parameters(), lr=1e-3)
    sorteio = random.Random(4)
    for passo in range(1, PASSOS_RL + 1):
        lote = sorteio.sample(perguntas, POR_PASSO)
        rs = responder(politica, lote, temp=1.0, vezes=GRUPO, gerador=gerador)
        pares = [p for p in lote for _ in range(GRUPO)]
        rec = torch.tensor([recompensa(r, a, b) for r, (a, b) in zip(rs, pares)])
        if embaralhar:  # o controle: as mesmas notas, trocadas de resposta ao acaso
            rec = rec[torch.randperm(len(rec), generator=gerador)]
        rec = rec.view(-1, GRUPO)
        vant = (rec - rec.mean(1, keepdim=True)) / (rec.std(1, keepdim=True) + 1e-6)
        lp = logp(politica, pares, rs)
        with torch.no_grad():
            lp_ref = logp(referencia, pares, rs)
        d = lp_ref - lp
        kl = (torch.exp(d) - d - 1).mean(1)
        perda = (-vant.reshape(-1) * lp.mean(1) + BETA * kl).mean()
        otim.zero_grad()
        perda.backward()
        torch.nn.utils.clip_grad_norm_(politica.parameters(), 1.0)
        otim.step()
        if mostrar and (passo == 1 or passo % 25 == 0):
            sinal = int((rec.std(1) > 0).sum())
            print(f'{passo} | {rec.mean():.2f} | {sinal} de {POR_PASSO}')


def rodar(semente, mostrar=False, embaralhar=False):
    semear(semente)
    exemplos, perguntas, teste = dados(semente)
    politica = GPT(**TAM)
    supervisionado(politica, exemplos)
    politica.eval()
    referencia = GPT(**TAM)
    referencia.load_state_dict(politica.state_dict())
    referencia.eval()
    g = torch.Generator().manual_seed(7)
    antes = acerto(politica, teste, g)
    tipos_antes = por_tipo(politica, exemplos, perguntas, teste) if mostrar else None
    if mostrar:
        print('passo | recompensa média | grupos com acertos e erros')
    grpo(politica, referencia, perguntas, g, mostrar, embaralhar)
    depois = acerto(politica, teste, g)
    if mostrar:
        tipos = por_tipo(politica, exemplos, perguntas, teste)
        print('sem sorteio, por tipo | somas | antes | depois')
        for nome, (n, a0) in tipos_antes.items():
            print(f'{nome} | {n} | {a0:.1%} | {tipos[nome][1]:.1%}')
    return antes, depois


def por_tipo(modelo, exemplos, perguntas, teste):
    """O acerto sem sorteio separado pelo que o treino viu, a soma invertida b + a,
    e pelo vai-um das unidades."""
    ex, qs = set(exemplos), set(perguntas)
    tipos = {'inversa entre os exemplos': [], 'inversa só entre as perguntas': [],
             'inversa inédita, ou a + a': [], 'com vai-um': [], 'sem vai-um': []}
    for a, b in teste:
        inv = (b, a)
        if a != b and inv in ex:
            tipos['inversa entre os exemplos'].append((a, b))
        elif a != b and inv in qs:
            tipos['inversa só entre as perguntas'].append((a, b))
        else:
            tipos['inversa inédita, ou a + a'].append((a, b))
        tipos['com vai-um' if a % 10 + b % 10 >= 10 else 'sem vai-um'].append((a, b))
    saida = {}
    for nome, pares in tipos.items():
        r = responder(modelo, pares)
        saida[nome] = (len(pares), sum(recompensa(x, a, b) for x, (a, b) in zip(r, pares)) / len(pares))
    return saida


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument('modo', choices=['uma', 'sementes'])
    ap.add_argument('--semente', type=int, default=0)
    ap.add_argument('--n', type=int, default=5)
    a = ap.parse_args()
    print(f'somas de 00+00 a 49+49 | {PASSOS_SFT} passos com 300 exemplos | '
          f'{PASSOS_RL} passos de GRPO, {POR_PASSO} perguntas x {GRUPO} respostas')
    if a.modo == 'uma':
        (g0, p0), (g1, p1) = rodar(a.semente, mostrar=True)
        print('teste, 500 somas | sem sorteio | alguma de 8 sorteadas')
        print(f'antes do GRPO | {g0:.1%} | {p0:.1%}')
        print(f'depois        | {g1:.1%} | {p1:.1%}')
        return
    print('semente | sem sorteio: antes, depois, controle | alguma de 8: antes, depois')
    ganhos, controle = [], []
    for s in range(a.n):
        (g0, p0), (g1, p1) = rodar(s)
        _, (gc, _) = rodar(s, embaralhar=True)
        ganhos.append(g1 - g0)
        controle.append(gc - g0)
        print(f'{s} | {g0:.1%}, {g1:.1%}, {gc:.1%} | {p0:.1%}, {p1:.1%}')
    for nome, x in (('GRPO', ganhos), ('controle', controle)):
        print(f'ganho sem sorteio, {nome} | de {min(x) * 100:+.1f} a {max(x) * 100:+.1f} pontos')


if __name__ == '__main__':
    main()
