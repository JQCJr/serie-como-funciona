"""A loss, o gradiente e as equações normais da Parte II (página 64)."""
import numpy as np

X = np.array([[2., 1.], [0., 1.], [1., -1.]])
y = np.array([5., 1., 1.])
n = len(y)

def loss(w):
    r = X @ w - y
    return r @ r / (2 * n)

w = np.zeros(2)
gradiente = X.T @ (X @ w - y) / n
print("loss em (0, 0):", loss(w), "| gradiente:", gradiente.round(4))
w = w - 0.3 * gradiente
print("depois de um passo:", w.round(4), "| loss:", round(loss(w), 4))
print("equações normais, solve:", np.linalg.solve(X.T @ X, X.T @ y))
w_ls, *_ = np.linalg.lstsq(X, y)
print("lstsq:", w_ls.round(6))
y2 = np.array([5., 2., 1.])
print("alvo (5, 2, 1):", np.linalg.lstsq(X, y2)[0].round(5), "| 27/14 e 19/14:",
      round(27 / 14, 5), round(19 / 14, 5))
