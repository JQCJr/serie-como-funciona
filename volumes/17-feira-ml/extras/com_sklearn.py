"""As encomendas preparadas com scikit-learn.

Requer: python3 -m pip install scikit-learn pandas
"""

from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parent.parent
dados = pd.read_csv(RAIZ / 'dados2' / 'encomendas.csv', dtype={'id_cliente': str})
# A mesma regra de faixa de encomendas.py: fora dela, o preço vira ausência.
dados['preco_centavos'] = dados['preco_centavos'].where(
    dados['preco_centavos'].between(500, 50000)
)
X = dados[['paginas', 'preco_centavos', 'genero', 'canal']]
y = dados['dias_ate_retirada']

# Todas as encomendas de um cliente ficam do mesmo lado.
divisor = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=2026)
treino, teste = next(divisor.split(X, y, groups=dados['id_cliente']))

numericas = Pipeline(
    [
        ('imputar', SimpleImputer(strategy='median', add_indicator=True)),
        ('escalar', StandardScaler()),
    ]
)
categorias = OneHotEncoder(handle_unknown='infrequent_if_exist', min_frequency=3)
preparo = ColumnTransformer(
    [
        ('num', numericas, ['paginas', 'preco_centavos']),
        ('cat', categorias, ['genero', 'canal']),
    ]
)
modelo = Pipeline([('preparo', preparo), ('regressor', Ridge(alpha=1.0))])

# fit aprende medianas, médias, desvios e categorias apenas nas linhas de treino.
modelo.fit(X.iloc[treino], y.iloc[treino])
erro = mean_absolute_error(y.iloc[teste], modelo.predict(X.iloc[teste]))
media = mean_absolute_error(y.iloc[teste], [y.iloc[treino].mean()] * len(teste))
print('linhas de treino e de teste |', len(treino), '|', len(teste))
print('colunas depois do preparo |', len(modelo[:-1].get_feature_names_out()))
print(f'MAE no teste | regressão linear {erro:.4f} | média do treino {media:.4f}')
