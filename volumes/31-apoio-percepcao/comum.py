"""O que todos os programas usam: os quatro modelos, com a versão fixada, as fotos, as gravações e as medidas.

Os programas rodam na CPU. Os modelos vêm do Hugging Face Hub uma vez, com python3 hub.py download.
"""
import json
import os
import sys
import wave
from pathlib import Path

os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS', '1')    # sem barras de progresso na saída
os.environ.setdefault('HF_HUB_VERBOSITY', 'error')            # sem o aviso de download sem conta
os.environ.setdefault('TRANSFORMERS_VERBOSITY', 'error')
os.environ.setdefault('TQDM_DISABLE', '1')

AQUI = Path(__file__).resolve().parent

# nome no Hub e commit fixado: o mesmo arquivo hoje e daqui a um ano
DETECTOR = ('hustvl/yolos-tiny', '95a90f3c189fbfca3bcfc6d7315b9e84d95dc2de')
SEGMENTADOR = ('openmmlab/upernet-convnext-tiny', '876ffc56b819a829448f7e81e9f8606deef6fb65')
FALA_PEQUENO = ('openai/whisper-tiny', '169d4a4341b33bc18d8881c4b69c2e104e1cc0af')
FALA_MEDIO = ('openai/whisper-base', 'e37978b90ca9030d5170a5c07aadb050351a65bb')
MODELOS = [DETECTOR, SEGMENTADOR, FALA_PEQUENO, FALA_MEDIO]
ARQUIVOS = ['*.json', '*.safetensors', '*.txt']                # só o necessário: nada de pickle


def pasta(modelo, rede=False):
    """A pasta do modelo no cache. Sem rede=True, não usa a internet e falha se faltar algo."""
    from huggingface_hub import snapshot_download
    nome, commit = modelo
    try:
        return snapshot_download(nome, revision=commit, allow_patterns=ARQUIVOS,
                                 local_files_only=not rede)
    except Exception:
        sys.exit(f'{nome}: fora do cache. Rode antes: python3 hub.py download')


def preparar_torch():
    """Uma thread na CPU e sem a barra 'Loading weights': a mesma conta em qualquer máquina."""
    import torch
    from transformers.utils import logging as registro
    registro.disable_progress_bar()
    torch.set_num_threads(1)
    return torch


# ---------- as fotos ----------

def anotacoes():
    """As seis fotos e o que uma pessoa marcou em cada uma, do COCO 2017."""
    return json.loads((AQUI / 'anotacoes.json').read_text(encoding='utf-8'))['imagens']


def foto(nome):
    """Uma das fotos, pelo nome sem extensão, como quarto ou sala."""
    from PIL import Image
    for a in anotacoes():
        if a['arquivo'] == nome + '.jpg':
            return Image.open(AQUI / 'imagens' / a['arquivo']).convert('RGB'), a
    sys.exit(f'Foto desconhecida: {nome}. As fotos: ' + ', '.join(a['arquivo'][:-4] for a in anotacoes()))


def iou(a, b):
    """Interseção sobre união de duas caixas [x, y, largura, altura]."""
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / (a[2] * a[3] + b[2] * b[3] - inter)


def dentro(a, b):
    """Que fração da caixa a está dentro da caixa b."""
    ix = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    return ix * iy / (a[2] * a[3])


def mascara(objeto, largura, altura):
    """A máscara de um objeto anotado, uma lista de linhas de 0 e 1.
    Polígono: desenhado. Multidão: o RLE do COCO, contado coluna por coluna."""
    from PIL import Image, ImageDraw
    if objeto['multidao']:
        plano = bytearray(largura * altura)
        pos, valor = 0, 0
        for n in objeto['rle']:
            for k in range(pos, pos + n):
                if valor:
                    coluna, linha = divmod(k, altura)
                    plano[linha * largura + coluna] = 1
            pos += n
            valor = 1 - valor
        return Image.frombytes('L', (largura, altura), bytes(plano))
    m = Image.new('L', (largura, altura), 0)
    d = ImageDraw.Draw(m)
    for p in objeto['poligonos']:
        d.polygon(p, fill=1)
    return m


# ---------- as gravações ----------

def leituras():
    """As oito leituras: arquivo e o texto lido, do Multilingual LibriSpeech."""
    linhas = (AQUI / 'fala' / 'referencias.tsv').read_text(encoding='utf-8').splitlines()[1:]
    return [(c[0], c[2]) for c in (l.split('\t') for l in linhas)]


def ler_wav(nome):
    """As amostras de um WAV de 16 bits, mono, como números entre -1 e 1."""
    import numpy as np
    with wave.open(str(AQUI / 'fala' / nome)) as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, 'esperado: mono, 16 bits'
        taxa, n = w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32) / 32768
    return x, taxa


def palavras(texto, acentos=True):
    """O texto como lista de palavras: minúsculas, sem pontuação, hífen vira espaço."""
    import re
    import unicodedata
    t = texto.lower().replace('-', ' ')
    if not acentos:
        t = ''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.combining(c))
    return re.sub(r"[^\w\s]", ' ', t).split()


def erros(ref, hip):
    """Distância de edição entre duas listas de palavras: trocas, sobras e faltas."""
    d = list(range(len(hip) + 1))
    for i in range(1, len(ref) + 1):
        ant, d[0] = d[:], i
        for j in range(1, len(hip) + 1):
            d[j] = min(ant[j] + 1, d[j - 1] + 1, ant[j - 1] + (ref[i - 1] != hip[j - 1]))
    return d[-1]
