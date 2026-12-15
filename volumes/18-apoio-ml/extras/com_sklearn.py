"""Os mesmos modelos com scikit-learn, nas mesmas partições.

Requer: python3 -m pip install scikit-learn
"""

import inspect
import sys
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_absolute_error, precision_score, recall_score
from sklearn.neighbors import KNeighborsRegressor
from sklearn.tree import DecisionTreeRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import carregar  # noqa: E402

(Xt, yt), (Xv, yv), _ = carregar()  # entradas padronizadas
(Bt, _), (Bv, _), _ = carregar(escalar=False)  # unidades originais, para as árvores

modelos = {
    'regressão linear': (LinearRegression(), Xt, Xv),
    '10 vizinhos': (KNeighborsRegressor(n_neighbors=10), Xt, Xv),
    'árvore, profundidade 4': (DecisionTreeRegressor(max_depth=4, random_state=0), Bt, Bv),
    'floresta de 50': (
        RandomForestRegressor(n_estimators=50, max_features=3, random_state=0),
        Bt,
        Bv,
    ),
}
print('modelo | MAE na validação')
for nome, (modelo, treino, validacao) in modelos.items():
    modelo.fit(treino, yt)
    print(f'{nome} | {mean_absolute_error(yv, modelo.predict(validacao)):.4f}')

(_, ct), (_, cv), _ = carregar(classe=True)
# Quase sem regularização. A versão 1.10 trocou o argumento C por alpha, que vale 1/C.
if 'alpha' in inspect.signature(LogisticRegression).parameters:
    logistica = LogisticRegression(alpha=1e-6, max_iter=5000)
else:
    logistica = LogisticRegression(C=1e6, max_iter=5000)
logistica.fit(Xt, ct)
aviso = logistica.predict_proba(Xv)[:, 1] >= 0.3
print(
    f'logística, limiar 0.3 | precisão {precision_score(cv, aviso):.4f} | '
    f'recall {recall_score(cv, aviso):.4f}'
)
