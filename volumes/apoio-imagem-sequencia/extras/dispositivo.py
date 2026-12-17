"""Escolhe onde as contas rodam: na GPU do Mac (mps) quando ela existe, senão na CPU."""
import sys

import torch


def escolher(pedido=None):
    """Devolve torch.device('mps') ou torch.device('cpu'). pedido força um dos dois."""
    if pedido == 'mps' and not torch.backends.mps.is_available():
        sys.exit('MPS indisponível nesta máquina. Use --device cpu.')
    if pedido:
        return torch.device(pedido)
    return torch.device('mps' if torch.backends.mps.is_available() else 'cpu')


def esperar(dispositivo):
    """Espera a GPU terminar o que já recebeu. Na CPU, não há o que esperar."""
    if dispositivo.type == 'mps':
        torch.mps.synchronize()
