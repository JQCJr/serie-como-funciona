"""Tokenizers: como cada modelo corta o texto, quanto custa o português e o formato de uma conversa.

Uso: python3 tokens.py split | count | chat
"""
import argparse

import comum
from transformers import AutoTokenizer

FRASES = [('pt', 'A feira abre de segunda a sábado, das 10h às 18h.'),
          ('en', 'The fair opens Monday to Saturday, from 10am to 6pm.')]


def tokenizers():
    return {'Qwen2.5': AutoTokenizer.from_pretrained(comum.pasta(comum.TEXTO)),
            'MiniLM': AutoTokenizer.from_pretrained(comum.pasta(comum.VETOR))}


def corta():
    for nome, tok in tokenizers().items():
        print(f'{nome} | vocabulário de {len(tok)} tokens')
        for lingua, frase in FRASES:
            ids = tok(frase, add_special_tokens=False)['input_ids']
            if nome == 'Qwen2.5':                      # o texto de cada token, com · no lugar do espaço
                pedacos = [tok.decode([i]).replace(' ', '·') for i in ids]
            else:                                      # o token como está no vocabulário: ▁ marca início de palavra
                pedacos = tok.convert_ids_to_tokens(ids)
            print(f'   {lingua} | {len(ids)} tokens | ' + '|'.join(pedacos))
    tok = tokenizers()['Qwen2.5']
    print('Qwen2.5, os tokens como estão no vocabulário:', tok.tokenize('às sábado'))


def conta():
    from acervo import ler_acervo
    textos = [t['texto'] for t in ler_acervo()]
    letras = sum(len(t) for t in textos)
    palavras = sum(len(t.split()) for t in textos)
    print(f'o acervo da feira: {len(textos)} trechos, {palavras} palavras, {letras} caracteres')
    print('tokenizer | tokens | tokens por palavra | caracteres por token')
    for nome, tok in tokenizers().items():
        n = sum(len(tok(t, add_special_tokens=False)['input_ids']) for t in textos)
        print(f'{nome} | {n} | {n / palavras:.2f} | {letras / n:.2f}')


def conversa():
    tok = tokenizers()['Qwen2.5']
    mensagens = [{'role': 'system', 'content': 'Você atende o público da feira de livros.'},
                 {'role': 'user', 'content': 'A feira abre no domingo?'}]
    texto = tok.apply_chat_template(mensagens, tokenize=False, add_generation_prompt=True)
    print(texto, end='')
    print('--- fim do texto montado |', len(tok(texto)['input_ids']), 'tokens')
    print('tokens especiais usados:', ' '.join(t for t in tok.all_special_tokens if t in texto))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('split', 'count', 'chat'))
    opt = cli.parse_args()
    {'split': corta, 'count': conta, 'chat': conversa}[opt.modo]()


if __name__ == '__main__':
    main()
