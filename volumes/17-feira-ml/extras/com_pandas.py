"""O painel da feira refeito com pandas.

Requer: python3 -m pip install pandas
"""

from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
texto = dict(dtype=str, encoding='utf-8')

catalogo = pd.read_csv(RAIZ / 'dados' / 'catalogo.csv', **texto).drop_duplicates()
calendario = pd.read_csv(RAIZ / 'dados' / 'calendario.csv', **texto)
vendas = pd.read_csv(RAIZ / 'dados' / 'vendas.csv', **texto).drop_duplicates()

# Depois de retirar as cópias exatas, cada evento precisa aparecer uma única vez.
assert vendas['id_evento'].is_unique, 'há duas versões do mesmo evento'
vendas['quantidade'] = vendas['quantidade'].astype(int)
totais = vendas.groupby(['data', 'id_livro'], as_index=False)['quantidade'].sum()

# A grade cruza todas as datas com todos os títulos; a junção à esquerda a preserva.
grade = calendario.merge(catalogo[['id_livro']], how='cross')
painel = grade.merge(totais, how='left', on=['data', 'id_livro'])
completo = painel['caixa'] == 'completo'
painel['y_exemplares'] = (
    painel['quantidade'].fillna(0).where(completo).astype('Int64')
)
painel = painel.rename(columns={'data': 'data_alvo'})
painel = painel[['data_alvo', 'id_livro', 'aberta', 'caixa', 'y_exemplares']]

referencia = pd.read_csv(RAIZ / 'referencia' / 'painel.csv', **texto)
referencia['y_exemplares'] = referencia['y_exemplares'].astype('Int64')
print('pares no painel |', len(painel))
print('exemplares observados |', painel['y_exemplares'].sum())
print('zeros observados |', (painel['y_exemplares'] == 0).sum())
print('igual a referencia/painel.csv |', painel.equals(referencia))
