"""Etapa 2 · O tokenizer: byte pair encoding (BPE) aprendido no corpus de treino.

Uso: python3 bpe.py train | encode "texto" | stats
"""

import json
import re
import sys
from collections import Counter

from comum import CORPUS, RAIZ, exigir

ARQUIVO = RAIZ / 'tokenizer.json'
ESPECIAIS = ['<|fim|>', '<|pergunta|>', '<|resposta|>']
TAMANHO = 512
# Antes de juntar bytes, o texto é cortado em pedaços: palavras com o espaço da
# frente, pontuação e espaços. Assim, nenhuma junção atravessa duas palavras.
PEDACO = re.compile(r' ?\w+| ?[^\w\s]+|\s+')


def treinar(texto, tamanho=TAMANHO):
    """Começa com os 256 bytes e junta, a cada passo, o par vizinho mais frequente.
    """
    palavras = Counter(tuple(p.encode()) for p in PEDACO.findall(texto))
    juncoes = []
    proximo = 256
    while proximo < tamanho - len(ESPECIAIS):
        pares = Counter()
        for p, n in palavras.items():
            for a, b in zip(p, p[1:]):
                pares[a, b] += n
        (a, b), _ = max(pares.items(), key=lambda kv: (kv[1], -kv[0][0], -kv[0][1]))
        juncoes.append((a, b))
        palavras = Counter(
            {juntar(p, a, b, proximo): n for p, n in palavras.items()}
        )
        proximo += 1
    return juncoes


def juntar(seq, a, b, novo):
    saida, i = [], 0
    while i < len(seq):
        if i + 1 < len(seq) and seq[i] == a and seq[i + 1] == b:
            saida.append(novo)
            i += 2
        else:
            saida.append(seq[i])
            i += 1
    return tuple(saida)


class Tokenizer:
    def __init__(self, juncoes):
        self.juncoes = {tuple(par): 256 + k for k, par in enumerate(juncoes)}
        self.bytes = {i: bytes([i]) for i in range(256)}
        for (a, b), novo in self.juncoes.items():
            self.bytes[novo] = self.bytes[a] + self.bytes[b]
        self.especial = {t: len(self.bytes) + k for k, t in enumerate(ESPECIAIS)}
        self.tamanho = len(self.bytes) + len(ESPECIAIS)

    @classmethod
    def carregar(cls):
        exigir(ARQUIVO, 'python3 bpe.py train')
        return cls(json.loads(ARQUIVO.read_text())['juncoes'])

    def codificar(self, texto):
        ids = []
        for parte in re.split(
            '(' + '|'.join(re.escape(t) for t in ESPECIAIS) + ')', texto
        ):
            if parte in self.especial:
                ids.append(self.especial[parte])
                continue
            for p in PEDACO.findall(parte):
                seq = tuple(p.encode())
                while len(seq) > 1:
                    # a junção aprendida primeiro tem prioridade, como no treino
                    par = min(
                        zip(seq, seq[1:]), key=lambda x: self.juncoes.get(x, 10**9)
                    )
                    if par not in self.juncoes:
                        break
                    seq = juntar(seq, *par, self.juncoes[par])
                ids.extend(seq)
        return ids

    def texto_de(self, i):
        nomes = {v: k for k, v in self.especial.items()}
        if i in nomes:
            return nomes[i]
        try:
            return self.bytes[i].decode('utf-8')
        except UnicodeDecodeError:  # um pedaço de letra acentuada: mostra os bytes
            return ''.join(f'<{b:02X}>' for b in self.bytes[i])

    def decodificar(self, ids):
        nomes = {v: k for k, v in self.especial.items()}
        partes, buf = [], b''
        for i in ids:
            if i in nomes:
                partes.append(buf.decode('utf-8', errors='replace') + nomes[i])
                buf = b''
            else:
                buf += self.bytes[i]
        return ''.join(partes) + buf.decode('utf-8', errors='replace')


def mostrar(tok, texto):
    ids = tok.codificar(texto)
    print('|'.join(tok.texto_de(i) for i in ids))
    print(
        f'{len(texto)} caracteres, {len(texto.encode())} bytes, {len(ids)} tokens'
    )


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'train'
    if modo == 'train':
        exigir(CORPUS / 'treino.txt', 'python3 corpus.py split')
        juncoes = treinar((CORPUS / 'treino.txt').read_text(encoding='utf-8'))
        ARQUIVO.write_text(json.dumps({'juncoes': juncoes}))
        tok = Tokenizer(juncoes)
        print(
            f'vocabulário | 256 bytes + {len(juncoes)} junções + {len(ESPECIAIS)} '
            f'especiais = {tok.tamanho}'
        )
        for k in (0, 1, 2, 3, 4, 5, 6, 7):
            a, b = juncoes[k]
            print(
                f'junção {k + 1} | {tok.texto_de(a)!r} + {tok.texto_de(b)!r} -> '
                f'{tok.texto_de(256 + k)!r}'
            )
        for k in (99, 199, len(juncoes) - 1):
            print(f'junção {k + 1} | {tok.texto_de(256 + k)!r}')
    elif modo == 'encode':
        mostrar(Tokenizer.carregar(), sys.argv[2])
    elif modo == 'stats':
        tok = Tokenizer.carregar()
        print('arquivo | caracteres | tokens | caracteres por token | volta igual')
        for nome in ('treino.txt', 'validacao.txt'):
            texto = (CORPUS / nome).read_text(encoding='utf-8')
            ids = tok.codificar(texto)
            print(
                f'{nome} | {len(texto)} | {len(ids)} | {len(texto) / len(ids):.2f} '
                f'| {tok.decodificar(ids) == texto}'
            )
    else:
        sys.exit('Uso: python3 bpe.py train | encode "texto" | stats')


if __name__ == '__main__':
    main()
