"""A árvore escolhida, treinada com 480 linhas, no teste (página 86)."""
from collections import Counter

from sklearn.metrics import mean_absolute_error
from sklearn.tree import DecisionTreeRegressor

from skl_comum import matriz, partes

X, y = matriz(partes['treino'] + partes['validacao'])
Xs, ys = matriz(partes['teste'])
testes = Counter()
for semente in range(10):            # random_state muda a ordem das colunas
    arvore = DecisionTreeRegressor(max_depth=4, random_state=semente).fit(X, y)
    testes[round(mean_absolute_error(ys, arvore.predict(Xs)), 4)] += 1
print('profundidade 4, random_state de 0 a 9 | MAE no teste e quantas vezes')
for erro, vezes in sorted(testes.items()):
    print(f'{erro:.4f} | {vezes}')
