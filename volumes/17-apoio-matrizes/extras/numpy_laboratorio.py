"""O treino do laboratório das duas colunas, com o NumPy (página 79)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lab_matrizes import ajustar, amostras

treino = np.array(amostras(32, 17, 0.02, 0.04))    # colunas a, b, y
X, y = treino[:, :2], treino[:, 2]                 # X tem forma (128, 2)

s = np.linalg.svd(X, compute_uv=False)
print("valores singulares:", s.round(4), "| cond(X):", round(np.linalg.cond(X), 2))

w_np = np.linalg.lstsq(X, y)[0]
w_lab = np.array(ajustar(amostras(32, 17, 0.02, 0.04)))
print("lstsq do NumPy:", w_np.round(4))
print("ajustar do lab:", w_lab.round(4))
print("iguais até 1e-9:", bool(np.abs(w_np - w_lab).max() < 1e-9))
lam = 0.001                                        # o lambda escolhido
n = len(y)
w_ridge = np.linalg.solve(X.T @ X + n * lam * np.eye(2), X.T @ y)
print("ridge com lambda 0.001:", w_ridge.round(5))
