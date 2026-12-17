"""Broadcasting: quando formas diferentes se combinam (página 63)."""
import numpy as np

X = np.array([[2, 1], [0, 1], [1, -1]])
y = np.array([5, 1, 1])
w = np.array([1.1, 0.5])           # os weights da página 28

centrado = X - X.mean(axis=0)        # (3, 2) menos (2,)
print("X - X.mean(axis=0):", centrado.round(4).tolist())
print("média das colunas centradas:", centrado.mean(axis=0).round(12) + 0)
print("X * [60, 60], em segundos:", (X * np.array([60, 60])).tolist())

coluna = X @ w.reshape(2, 1)         # forma (3, 1), e não (3,)
errado = coluna - y                  # (3, 1) menos (3,) vira (3, 3)
print("coluna.shape:", coluna.shape, "| (coluna - y).shape:", errado.shape)
print("coluna - y:", errado.round(4).tolist())
certo = coluna.ravel() - y
print("resíduos com ravel:", certo, "| forma:", certo.shape)
