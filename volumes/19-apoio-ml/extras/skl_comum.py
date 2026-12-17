"""As partições e as dobras de base.py, no formato que o scikit-learn espera."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import alvo, bruto, dividir, dobras, ler  # noqa: E402

partes = dividir(ler())


def matriz(linhas):
    """X nas unidades originais e y, o alvo em dias."""
    X = np.array([bruto(r) for r in linhas])
    y = np.array([alvo(r) for r in linhas])
    return X, y


def dobras_prontas(linhas):
    """As cinco dobras por cliente de base.py, como pares de índices."""
    posicao = {id(r): i for i, r in enumerate(linhas)}
    pares = []
    for dentro, fora in dobras(linhas):
        pares.append(([posicao[id(r)] for r in dentro],
                      [posicao[id(r)] for r in fora]))
    return pares
