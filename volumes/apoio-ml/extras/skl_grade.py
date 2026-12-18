"""A busca em grade da página 73, com GridSearchCV (página 86)."""
from sklearn.model_selection import GridSearchCV
from sklearn.tree import DecisionTreeRegressor

from skl_comum import dobras_prontas, matriz, partes

linhas = partes['treino'] + partes['validacao']
X, y = matriz(linhas)
grade = GridSearchCV(
    DecisionTreeRegressor(random_state=0),
    {'max_depth': [3, 4, 6, 10], 'min_samples_leaf': [1, 5, 10, 20]},
    cv=dobras_prontas(linhas), scoring='neg_mean_absolute_error',
)
grade.fit(X, y)                    # 16 combinações vezes 5 dobras, e um refit
r = grade.cv_results_
print('profundidade | mínimo por folha | MAE médio | desvio')
combinacoes = zip(r['param_max_depth'], r['param_min_samples_leaf'],
                  -r['mean_test_score'], r['std_test_score'])
for p, m, media, desvio in combinacoes:
    print(f'{p} | {m} | {media:.4f} | {desvio:.4f}')
print('melhor:', grade.best_params_, f'| {-grade.best_score_:.4f}')
