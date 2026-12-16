"""Embeddings com o transformers: a média dos vetores dos tokens, feita à mão, e a medida do volume 28.

Uso: python3 embed.py pool | measure [--device cpu|mps]

Copiado do laboratório do volume 29, sem mudanças.
"""
import argparse

import torch
from transformers import AutoModel, AutoTokenizer

import comum
from acervo import TIPOS, acerto, ler_acervo, ler_perguntas, media, ordenar, rr

LIMITE = 128          # o máximo de tokens que o modelo foi ajustado para ler, em sentence_bert_config.json


class Vetores:
    """Texto -> vetor de 384 números: tokenizer, modelo, média dos tokens e normalização."""

    def __init__(self, dispositivo='cpu'):
        pasta = comum.pasta(comum.VETOR)
        self.tok = AutoTokenizer.from_pretrained(pasta)
        self.modelo = AutoModel.from_pretrained(pasta).to(dispositivo).eval()
        self.dispositivo = dispositivo

    def __call__(self, textos):
        lote = self.tok(textos, padding=True, truncation=True, max_length=LIMITE,
                        return_tensors='pt').to(self.dispositivo)
        with torch.no_grad():
            saida = self.modelo(**lote).last_hidden_state          # (textos, tokens, 384)
        mascara = lote['attention_mask'].unsqueeze(-1).float()      # 1 nos tokens reais
        media_ = (saida * mascara).sum(dim=1) / mascara.sum(dim=1)  # média dos tokens reais
        return torch.nn.functional.normalize(media_, dim=1).cpu()


def junta():
    v = Vetores()
    frases = ['Até quando posso buscar o que encomendei?',
              'Os livros reservados podem ser retirados na banca até sexta-feira.',
              'A feira não faz entrega em domicílio.']
    lote = v.tok(frases, padding=True, return_tensors='pt')
    print('tokens por frase:', lote['attention_mask'].sum(dim=1).tolist(), '| o lote foi completado até', lote['input_ids'].shape[1])
    with torch.no_grad():
        print('last_hidden_state:', tuple(v.modelo(**lote).last_hidden_state.shape), '| um vetor por token')
    e = v(frases)
    print('depois da média e da normalização:', tuple(e.shape), '| comprimento', [round(x, 4) for x in e.norm(dim=1).tolist()])
    s = e @ e.T
    print(f'cosseno, pergunta e retirada: {s[0, 1]:.4f} | pergunta e entrega: {s[0, 2]:.4f}')
    sozinha = v([frases[0]])
    print(f'a pergunta sozinha e dentro do lote: diferença máxima {(sozinha[0] - e[0]).abs().max().item():.1e}')


def mede(dispositivo='cpu'):
    v = Vetores(dispositivo)
    trechos, perguntas = ler_acervo(), ler_perguntas()
    ids = [t['id'] for t in trechos]
    matriz = v([t['titulo'] + '. ' + t['texto'] for t in trechos])
    q = v([p['texto'] for p in perguntas])
    ordens = [ordenar((matriz @ qi).tolist(), ids) for qi in q]
    por_tipo = {t: [] for t in TIPOS}
    for p, o in zip(perguntas, ordens):
        por_tipo[p['tipo']].append(acerto(o, p['relevantes'], 3))
    todas = [x for xs in por_tipo.values() for x in xs]
    a1 = media(acerto(o, p['relevantes'], 1) for p, o in zip(perguntas, ordens))
    mrr = media(rr(o, p['relevantes']) for p, o in zip(perguntas, ordens))
    print(f'{len(trechos)} trechos | {len(perguntas)} perguntas | o mesmo modelo da busca da feira, sem sentence-transformers')
    print('método | mesmas palavras | outras palavras | nome ou código | todas | acerto no 1º | MRR')
    print('modelo real | ' + ' | '.join(f'{media(por_tipo[t]):.4f}' for t in TIPOS) + f' | {media(todas):.4f} | {a1:.4f} | {mrr:.4f}')
    falhas = [p['id'] for p, o in zip(perguntas, ordens) if not acerto(o, p['relevantes'], 3)]
    print('sem acerto entre os 3 |', ' '.join(falhas))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('pool', 'measure'))
    cli.add_argument('--device', dest='dispositivo', choices=('cpu', 'mps'), default='cpu')
    opt = cli.parse_args()
    if opt.modo == 'measure':
        mede(comum.escolher(opt.dispositivo))
    else:
        junta()


if __name__ == '__main__':
    main()
