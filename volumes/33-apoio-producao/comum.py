"""O que todos os programas usam: os dois modelos, com a versão fixada, o dispositivo e o silêncio dos avisos.

Copiado do laboratório do volume 29, sem mudanças.
"""
import os
import sys

os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS', '1')    # sem barras de progresso na saída
os.environ.setdefault('HF_HUB_VERBOSITY', 'error')            # sem o aviso de download sem conta
os.environ.setdefault('TRANSFORMERS_VERBOSITY', 'error')
os.environ.setdefault('TQDM_DISABLE', '1')

import torch  # noqa: E402
from transformers.utils import logging as _registro  # noqa: E402

_registro.disable_progress_bar()                                # sem a barra 'Loading weights'

# nome no Hub e commit fixado: o mesmo arquivo hoje e daqui a um ano
TEXTO = ('Qwen/Qwen2.5-0.5B-Instruct', '7ae557604adf67be50417f59c2c2f167def9a775')
VETOR = ('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2', 'e8f8c211226b894fcb81acc59f3b34ba3efd5f42')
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


def escolher(pedido=None):
    """'mps' se houver GPU da Apple, senão 'cpu'. pedido força um dos dois."""
    if pedido == 'mps' and not torch.backends.mps.is_available():
        sys.exit('MPS indisponível nesta máquina. Use --device cpu.')
    if pedido:
        return torch.device(pedido)
    return torch.device('mps' if torch.backends.mps.is_available() else 'cpu')


def esperar(dispositivo):
    if dispositivo.type == 'mps':
        torch.mps.synchronize()
