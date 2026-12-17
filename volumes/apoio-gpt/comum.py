"""Peças usadas por todos os programas: pastas, sementes e o dispositivo."""

import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CORPUS = RAIZ / 'corpus'
SEMENTE = 2026


def semear(semente=SEMENTE):
    """Fixa os sorteios do Python e do PyTorch e usa uma thread, para que a CPU
    repita os números."""
    import torch

    random.seed(semente)
    torch.manual_seed(semente)
    torch.set_num_threads(1)
    # na GPU do Mac, um algoritmo sem versão determinística só gera um aviso
    torch.use_deterministic_algorithms(True, warn_only=True)


def dispositivo(pedido='cpu'):
    """cpu por padrão, como na montagem. mps usa a GPU do Mac, quando ela existe."""
    import torch

    if pedido == 'mps' and not torch.backends.mps.is_available():
        sys.exit('MPS indisponível nesta máquina. Use --device cpu.')
    return torch.device(pedido)


def exigir(caminho, comando):
    """Para com uma mensagem quando falta um arquivo que outro comando grava."""
    if not Path(caminho).exists():
        sys.exit(f'Falta {Path(caminho).relative_to(RAIZ)}. Rode antes: {comando}')
