"""Etapa 1 · O corpus: montar, tirar repetições e separar treino e validação.

Uso: python3 corpus.py build | dedup | split
"""

import hashlib
import json
import random
import re
import sys

from comum import CORPUS, RAIZ, SEMENTE, exigir

GENEROS = {
    'Poesia': [
        'Poemas curtos sobre {a}.',
        'Versos sobre {a}, escritos ao longo de dez anos.',
    ],
    'Ficção': [
        'Romance sobre {a}.',
        'Contos sobre {a}, contados por uma mesma narradora.',
    ],
    'Infantil': [
        'Uma história ilustrada sobre {a}.',
        'Um livro para ler em voz alta sobre {a}.',
    ],
    'Técnico': [
        'Um guia prático sobre {a}, com exemplos resolvidos.',
        'Introdução a {a} para quem está começando.',
    ],
    'História': [
        'A história de {a}, contada em documentos e fotografias.',
        'Dois séculos de {a}.',
    ],
    'Culinária': [
        'Receitas sobre {a}, para todos os dias.',
        'Pratos simples sobre {a}.',
    ],
}
ASSUNTOS = {
    'Poesia': [
        'o mar',
        'a cidade à noite',
        'o ofício de escrever',
        'a infância',
        'as estações',
        'a chuva',
    ],
    'Ficção': [
        'uma cidade pequena',
        'uma família de pescadores',
        'uma viagem de trem',
        'um verão no interior',
        'uma livraria antiga',
        'dois irmãos que não se falam',
    ],
    'Infantil': [
        'um gato curioso',
        'os bichos do quintal',
        'as cores',
        'os números',
        'uma árvore que fala',
        'o primeiro dia de aula',
    ],
    'Técnico': [
        'redes de computadores',
        'programação em Python',
        'estatística',
        'bancos de dados',
        'eletrônica',
        'cálculo',
    ],
    'História': [
        'uma capital',
        'o porto da cidade',
        'as ferrovias',
        'a imprensa',
        'os mercados',
        'as feiras',
    ],
    'Culinária': [
        'o almoço de domingo',
        'os pães caseiros',
        'as sopas',
        'as frutas da estação',
        'os doces',
        'a cozinha do sertão',
    ],
}
PALAVRAS = [
    'Mar',
    'Vento',
    'Papel',
    'Praça',
    'Rio',
    'Ponte',
    'Casa',
    'Jardim',
    'Caderno',
    'Mapa',
    'Porto',
    'Sertão',
    'Janela',
    'Estrada',
    'Farol',
    'Quintal',
    'Cidade',
    'Noite',
    'Manhã',
    'Chuva',
]
LIGA = ['e', 'de', 'sem', 'sobre']
MESES = ['março', 'abril', 'maio', 'junho', 'julho', 'agosto']
AVISOS = [
    'O título {n:03d}, {t}, está esgotado. A reposição está prevista para {d}.',
    'A sessão de autógrafos de {d} foi transferida para as {h}h, no mesmo '
    'auditório.',
    'No feriado de {d}, a feira abre das {h}h às 18h.',
    'O elevador está em manutenção até {d}. O acesso ao segundo piso é feito pela '
    'rampa.',
    'Os títulos de {g} têm vinte por cento de desconto até {d}.',
    'O título {n:03d}, {t}, voltou ao estoque em {d}. Quem está na lista de espera '
    'recebe um e-mail.',
    'O pagamento por Pix ficou indisponível em {d} e já foi normalizado.',
]


def regras(arquivo):
    """As regras de um arquivo de fontes, cada uma como um documento só."""
    linhas = (RAIZ / 'fontes' / arquivo).read_text(encoding='utf-8').splitlines()
    partes = []
    for i, linha in enumerate(linhas):
        m = re.match(r'## (\S+) \| (.+)', linha)
        if m:
            partes.append(f'{m.group(1)}. {m.group(2)}. {linhas[i + 1]}')
    return '\n'.join(partes)


def titulo(sorteio):
    a, b = sorteio.sample(PALAVRAS, 2)
    return f'{a} {sorteio.choice(LIGA)} {b.lower()}'


def montar():
    sorteio = random.Random(SEMENTE)
    docs, catalogo = [], []
    for n in range(1, 401):
        g = sorteio.choice(sorted(GENEROS))
        t = titulo(sorteio)
        pag = sorteio.randrange(40, 600, 4)
        desc = sorteio.choice(GENEROS[g]).format(a=sorteio.choice(ASSUNTOS[g]))
        catalogo.append((n, t, g))
        docs.append(
            ('catalogo', f'Título {n:03d}, {t}. {g}, {pag} páginas. {desc}')
        )
    semanas = []
    for s in range(60):
        mes = MESES[s // 10]
        avisos = []
        for _ in range(4):
            n, t, g = sorteio.choice(catalogo)
            d = f'{sorteio.randint(1, 28)} de {mes}'
            avisos.append(
                sorteio.choice(AVISOS).format(
                    n=n, t=t, g=g.lower(), d=d, h=sorteio.choice([10, 11, 12, 14])
                )
            )
        semanas.append(f'Avisos da semana {s + 1}. ' + ' '.join(avisos))
    docs += [('avisos', a) for a in semanas]
    # 20 boletins são republicados com uma palavra a mais no título: quase
    # repetições
    for s in sorteio.sample(range(60), 20):
        docs.append(('avisos', semanas[s].replace('. ', ', republicados. ', 1)))
    # cada um dos 30 boletins traz o regulamento e as perguntas frequentes inteiros:
    # repetições exatas
    for _ in range(30):
        docs.append(('regulamento', regras('regulamento.txt')))
        docs.append(('perguntas', regras('perguntas_frequentes.txt')))
    sorteio.shuffle(docs)
    return [
        {'id': f'D{i:04d}', 'fonte': f, 'texto': t}
        for i, (f, t) in enumerate(docs, 1)
    ]


def gravar(nome, docs):
    CORPUS.mkdir(exist_ok=True)
    with open(CORPUS / nome, 'w', encoding='utf-8') as arq:
        for d in docs:
            arq.write(json.dumps(d, ensure_ascii=False) + '\n')


def ler(nome):
    return [json.loads(l) for l in open(CORPUS / nome, encoding='utf-8')]


def resumo(docs):
    print('fonte | documentos | palavras')
    for f in ('catalogo', 'avisos', 'regulamento', 'perguntas'):
        ds = [d for d in docs if d['fonte'] == f]
        print(f'{f} | {len(ds)} | {sum(len(d["texto"].split()) for d in ds)}')
    print(f'total | {len(docs)} | {sum(len(d["texto"].split()) for d in docs)}')


# ---- repetições exatas e quase repetições ----


def telhas(texto, k=3):
    """Os trechos de k palavras seguidas de um texto: as 'telhas' (shingles) que se
    comparam."""
    p = re.findall(r'\w+', texto.lower())
    return {' '.join(p[i : i + k]) for i in range(len(p) - k + 1)}


def jaccard(a, b):
    return len(a & b) / len(a | b)


def minhash(conjunto, n=32):
    """Para cada uma de n funções de resumo, o menor valor no conjunto. Dois
    conjuntos parecidos têm, em muitas posições, o mesmo mínimo."""
    return [
        min(
            int(hashlib.md5(f'{i}|{s}'.encode()).hexdigest()[:8], 16)
            for s in conjunto
        )
        for i in range(n)
    ]


def dedup(docs, limite=0.8, bandas=8):
    vistos, exatos, unicos = set(), 0, []
    for d in docs:
        h = hashlib.sha256(d['texto'].encode()).hexdigest()
        if h in vistos:
            exatos += 1
            continue
        vistos.add(h)
        unicos.append(d)
    # MinHash com bandas: só os pares que coincidem em uma banda inteira são
    # comparados
    sig = {d['id']: minhash(telhas(d['texto'])) for d in unicos}
    linhas = 32 // bandas
    baldes, candidatos = {}, set()
    for d in unicos:
        for b in range(bandas):
            chave = (b, tuple(sig[d['id']][b * linhas : (b + 1) * linhas]))
            for outro in baldes.get(chave, []):
                candidatos.add((outro, d['id']))
            baldes.setdefault(chave, []).append(d['id'])
    por_id = {d['id']: d for d in unicos}
    fora, exemplo = set(), None
    for a, b in sorted(candidatos):
        j = jaccard(telhas(por_id[a]['texto']), telhas(por_id[b]['texto']))
        if j >= limite and a not in fora:
            fora.add(b)
            exemplo = exemplo or (a, b, j)
    return (
        [d for d in unicos if d['id'] not in fora],
        exatos,
        len(candidatos),
        len(fora),
        exemplo,
    )


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if modo == 'build':
        docs = montar()
        gravar('bruto.jsonl', docs)
        resumo(docs)
    elif modo == 'dedup':
        exigir(CORPUS / 'bruto.jsonl', 'python3 corpus.py build')
        docs = ler('bruto.jsonl')
        limpos, exatos, cand, quase, ex = dedup(docs)
        gravar('limpo.jsonl', limpos)
        print(f'repetições exatas | {exatos}')
        print(f'pares candidatos pelo MinHash | {cand}')
        print(f'quase repetições, Jaccard >= 0,8 | {quase}')
        a, b, j = ex
        print(f'exemplo | {a} e {b} | Jaccard {j:.2f}')
        resumo(limpos)
    elif modo == 'split':
        exigir(CORPUS / 'limpo.jsonl', 'python3 corpus.py dedup')
        docs = ler('limpo.jsonl')
        sorteio = random.Random(SEMENTE)
        # a validação sai do catálogo e dos avisos; o regulamento e as perguntas
        # ficam no treino
        ids = sorted(d['id'] for d in docs if d['fonte'] in ('catalogo', 'avisos'))
        sorteio.shuffle(ids)
        val = set(ids[: len(docs) // 10])
        # Para o experimento da Parte II: o treino com as repetições, menos as
        # cópias da validação
        val_telhas = [telhas(d['texto']) for d in docs if d['id'] in val]
        bruto = [
            d
            for d in ler('bruto.jsonl')
            if d['id'] not in val
            and all(jaccard(telhas(d['texto']), v) < 0.8 for v in val_telhas)
        ]
        for nome, parte in (
            ('treino.txt', [d for d in docs if d['id'] not in val]),
            ('validacao.txt', [d for d in docs if d['id'] in val]),
            ('treino-com-repeticoes.txt', bruto),
        ):
            texto = '\n\n'.join(d['texto'] for d in parte) + '\n'
            (CORPUS / nome).write_text(texto, encoding='utf-8')
            print(f'{nome} | {len(parte)} documentos | {len(texto)} caracteres')
    else:
        sys.exit('Uso: python3 corpus.py build | dedup | split')


if __name__ == '__main__':
    main()
