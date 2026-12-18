"""O preparo e o modelo em um objeto só: o Pipeline (página 84)."""
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from skl_comum import matriz, partes

Xt, yt = matriz(partes['treino'])
Xv, yv = matriz(partes['validacao'])
print('treino', Xt.shape, '| validação', Xv.shape)

# Páginas e preço ganham escala; site e os três gêneros passam como estão.
escala = ColumnTransformer([('num', StandardScaler(), [0, 1])],
                           remainder='passthrough')
pipe = make_pipeline(escala, LinearRegression())
pipe.fit(Xt, yt)                             # a escala aprende só com o treino
erro = mean_absolute_error(yv, pipe.predict(Xv))
print(f'regressão linear | MAE na validação {erro:.4f}')
num, reta = pipe[0].named_transformers_['num'], pipe[-1]
print('escala | médias', num.mean_.round(1), '| desvios', num.scale_.round(1))
print('weights:', reta.coef_.round(4), '| intercepto:', round(reta.intercept_, 4))
