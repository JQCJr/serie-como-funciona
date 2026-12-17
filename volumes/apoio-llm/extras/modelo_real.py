"""O percurso do volume com um modelo de verdade, pequeno o bastante para a CPU.

Uso: python3 extras/modelo_real.py
Pede o torch e o transformers: python3 -m pip install torch transformers
Na primeira vez, baixa o Qwen2.5-0.5B-Instruct, cerca de 1 GB.
"""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODELO = 'Qwen/Qwen2.5-0.5B-Instruct'
REVISAO = '7ae557604adf67be50417f59c2c2f167def9a775'  # a versão fixada pelo commit
FRASE = 'O gato dormiu no'


def peca(tok, i):
    """O texto de um token, com · no lugar do espaço, como na página 8."""
    return tok.decode([i]).replace(' ', '·')


def main():
    tok = AutoTokenizer.from_pretrained(MODELO, revision=REVISAO)
    modelo = AutoModelForCausalLM.from_pretrained(MODELO, revision=REVISAO,
                                                  dtype=torch.float32).eval()
    n = sum(p.numel() for p in modelo.parameters())
    print(f'{MODELO} | {n / 1e6:.0f} milhões de parâmetros | '
          f'vocabulário de {len(tok)} tokens')
    ids = tok(FRASE)['input_ids']
    print('tokens:', ' | '.join(peca(tok, i) for i in ids))
    print('IDs:   ', ids)
    with torch.no_grad():
        logits = modelo(torch.tensor([ids])).logits[0, -1]
    for t in (1.0, 0.5, 1.5):
        p = torch.softmax(logits / t, dim=-1)
        top = torch.topk(p, 5)
        lista = ', '.join(f'{peca(tok, int(i))} {float(v):.1%}'
                          for v, i in zip(top.values, top.indices))
        print(f'temperatura {t}: {lista}')
    saida = modelo.generate(torch.tensor([ids]), max_new_tokens=8, do_sample=False)
    print('com a escolha mais provável, 8 tokens:', repr(tok.decode(saida[0])))


if __name__ == '__main__':
    main()
