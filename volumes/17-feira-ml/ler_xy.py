from preparar import ATRIBUTOS, ALVO, RAIZ
from avaliar import dados

linhas = dados(RAIZ / "saida", "treino")
X = [[float(r[c]) for c in ATRIBUTOS] for r in linhas]
y = [int(r[ALVO]) for r in linhas]
print(len(X), len(X[0]), len(y))
