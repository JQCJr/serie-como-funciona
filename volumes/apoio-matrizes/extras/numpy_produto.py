"""O produto de matrizes e a regra das formas (página 75)."""
import numpy as np

M = np.array([[1, 2], [3, 4]])
N = np.array([[5, 6], [7, 8]])
X = np.array([[2, 1], [0, 1], [1, -1]])
w = np.array([2, 1])

print("M @ N:", (M @ N).tolist())
print("N @ M:", (N @ M).tolist())
print("M * N, entrada por entrada:", (M * N).tolist())
print("X @ M tem forma", (X @ M).shape)
try:
    M @ X
except ValueError:
    print("M @ X: ValueError; as formas", M.shape, "e", X.shape, "não encaixam")
print("X.T @ X:", (X.T @ X).tolist())
