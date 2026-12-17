"""O começo de um arquivo GGUF, lido só com a biblioteca padrão: cabeçalho, metadados
e o tipo de cada tensor. Não carrega os weights nem executa nada do arquivo.

Uso: python3 gguf.py ARQUIVO.gguf [--all]
No Mac, os arquivos do Ollama ficam em ~/.ollama/models/blobs (os maiores são os
modelos), e os do llama-server -hf, no cache do Hugging Face.
"""
import argparse
import struct
from collections import Counter

ESCALARES = {0: '<B', 1: '<b', 2: '<H', 3: '<h', 4: '<I', 5: '<i', 6: '<f', 7: '<?',
             10: '<Q', 11: '<q', 12: '<d'}
TIPOS = {0: 'F32', 1: 'F16', 2: 'Q4_0', 3: 'Q4_1', 6: 'Q5_0', 7: 'Q5_1', 8: 'Q8_0',
         10: 'Q2_K', 11: 'Q3_K', 12: 'Q4_K', 13: 'Q5_K', 14: 'Q6_K', 30: 'BF16'}
CHAVES = ['general.architecture', 'general.name', 'general.file_type',
          '{a}.block_count', '{a}.context_length', '{a}.embedding_length',
          '{a}.attention.head_count', '{a}.attention.head_count_kv',
          'tokenizer.ggml.model']


class Leitor:
    def __init__(self, arquivo):
        self.f = open(arquivo, 'rb')

    def ler(self, formato):
        n = struct.calcsize(formato)
        return struct.unpack(formato, self.f.read(n))[0]

    def texto(self):
        return self.f.read(self.ler('<Q')).decode('utf-8', 'replace')

    def valor(self, tipo):
        if tipo == 8:
            return self.texto()
        if tipo == 9:                       # lista: o tipo dos itens e quantos são
            interno, n = self.ler('<I'), self.ler('<Q')
            itens = [self.valor(interno) for _ in range(n)]
            return itens
        return self.ler(ESCALARES[tipo])


def ler_cabecalho(arquivo):
    r = Leitor(arquivo)
    if r.f.read(4) != b'GGUF':
        raise SystemExit('não é um arquivo GGUF: os 4 primeiros bytes não são GGUF')
    versao, n_tensores, n_meta = r.ler('<I'), r.ler('<Q'), r.ler('<Q')
    meta = {}
    for _ in range(n_meta):
        chave = r.texto()
        meta[chave] = r.valor(r.ler('<I'))
    tensores = []
    for _ in range(n_tensores):
        nome = r.texto()
        dims = [r.ler('<Q') for _ in range(r.ler('<I'))]
        tipo, _deslocamento = r.ler('<I'), r.ler('<Q')
        tensores.append((nome, dims, TIPOS.get(tipo, f'tipo {tipo}')))
    return versao, meta, tensores


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    ap.add_argument('arquivo')
    ap.add_argument('--all', action='store_true', help='todos os metadados')
    a = ap.parse_args()
    versao, meta, tensores = ler_cabecalho(a.arquivo)
    print(f'GGUF versão {versao} | {len(meta)} metadados | {len(tensores)} tensores')
    arq = meta.get('general.architecture', '')
    chaves = sorted(meta) if a.all else [c.format(a=arq) for c in CHAVES]
    for chave in chaves:
        if chave in meta:
            v = meta[chave]
            v = f'lista de {len(v)} itens' if isinstance(v, list) else v
            print(f'   {chave} = {v}')
    if 'tokenizer.ggml.tokens' in meta:
        print(f'   tokenizer.ggml.tokens = lista de {len(meta["tokenizer.ggml.tokens"])}')
    parametros = Counter()
    for _nome, dims, tipo in tensores:
        n = 1
        for d in dims:
            n *= d
        parametros[tipo] += n
    total = sum(parametros.values())
    def pontos(n):
        return f'{n:,}'.replace(',', '.')

    print(f'parâmetros por tipo, de {pontos(total)} no total:')
    for tipo, n in parametros.most_common():
        print(f'   {tipo:5s} {pontos(n):>12s} ({n / total:.0%})')


if __name__ == '__main__':
    main()
