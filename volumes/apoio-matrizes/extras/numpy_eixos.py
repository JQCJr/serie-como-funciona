"""Somar e tirar médias ao longo de um eixo (página 76)."""
import numpy as np

X = np.array([[2, 1], [0, 1], [1, -1]])

print("X.sum():", X.sum())
print("X.sum(axis=0), por motor:", X.sum(axis=0))
print("X.sum(axis=1), por ciclo:", X.sum(axis=1))
print("X.mean(axis=0):", X.mean(axis=0).round(4))
print("X.mean(axis=0, keepdims=True).shape:", X.mean(axis=0, keepdims=True).shape)
print("X.max(axis=0):", X.max(axis=0), "| X.argmax(axis=0):", X.argmax(axis=0))
