"""Cross-validation por cliente com cross_val_score (página 85)."""
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from skl_comum import dobras_prontas, matriz, partes

linhas = partes['treino'] + partes['validacao']
X, y = matriz(linhas)
clientes = [r['id_cliente'] for r in linhas]
escala = ColumnTransformer([('num', StandardScaler(), [0, 1])],
                           remainder='passthrough')
modelos = {
    'regressão linear': make_pipeline(escala, LinearRegression()),
    'árvore, profundidade 4': DecisionTreeRegressor(max_depth=4, random_state=0),
}
mae = 'neg_mean_absolute_error'
print('modelo | as dobras de base.py: média, desvio | GroupKFold: média')
for nome, modelo in modelos.items():
    nossas = -cross_val_score(modelo, X, y, cv=dobras_prontas(linhas), scoring=mae)
    grupos = -cross_val_score(modelo, X, y, cv=GroupKFold(n_splits=5),
                              groups=clientes, scoring=mae)
    print(f'{nome} | {nossas.mean():.4f}, {nossas.std():.4f} | '
          f'{grupos.mean():.4f}')
print('dobra a dobra, regressão linear:',
      (-cross_val_score(modelos['regressão linear'], X, y,
                        cv=dobras_prontas(linhas), scoring=mae)).round(4))
