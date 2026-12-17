"""Os três ciclos da Parte I como arrays do NumPy (página 74)."""
import numpy as np

X = np.array([[2, 1],
              [0, 1],
              [1, -1]])            # três ciclos; colunas: motor A, motor B
w = np.array([2, 1])               # Wh por minuto de A e de B

print("X.shape:", X.shape, "| w.shape:", w.shape, "| X.dtype:", X.dtype)
print("primeiro ciclo, X[0]:", X[0])
print("motor A, X[:, 0]:", X[:, 0])
print("terceiro ciclo, X[2] @ w:", X[2] @ w)
print("o batch, X @ w:", X @ w)
print("com a referência, 20 + X @ w:", 20 + X @ w)
