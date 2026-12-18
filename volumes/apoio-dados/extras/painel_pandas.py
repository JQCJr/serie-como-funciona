"""O painel e as partições de preparar.py, passo a passo, com pandas.

    python3 extras/painel_pandas.py 1      (um passo: 1 a 6)
    python3 extras/painel_pandas.py        (todos, e a conferência final)

Requer: python3 -m pip install pandas
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
TEXTO = dict(dtype=str, encoding='utf-8')
PREVISAO = '2026-06-29'
ATRIBUTOS = ['sabado', 'lag_7d', 'tem_lag_7d', 'media_7d', 'n_dias_7d']


def ler():
    """Passo 1: as três fontes, todas as colunas como texto."""
    pasta = RAIZ / 'dados'
    catalogo = pd.read_csv(pasta / 'catalogo.csv', **TEXTO)
    calendario = pd.read_csv(pasta / 'calendario.csv', **TEXTO)
    vendas = pd.read_csv(pasta / 'vendas.csv', **TEXTO)
    return catalogo, calendario, vendas


def limpar(catalogo, vendas):
    """Passo 2: retirar cópias exatas e conferir as chaves."""
    catalogo = catalogo.drop_duplicates()
    vendas = vendas.drop_duplicates()
    assert catalogo['id_livro'].is_unique, 'um livro com duas descrições'
    assert vendas['id_evento'].is_unique, 'há duas versões do mesmo evento'
    vendas = vendas.assign(quantidade=vendas['quantidade'].astype(int))
    # as duas recusas de preparar.py: sem elas, astype aceita -2 e o merge esquece o livro
    assert (vendas['quantidade'] > 0).all(), 'quantidade deve ser inteira e positiva'
    assert vendas['id_livro'].isin(catalogo['id_livro']).all(), 'livro desconhecido'
    return catalogo, vendas


def somar(vendas):
    """Passo 3: exemplares por dia e livro."""
    return vendas.groupby(['data', 'id_livro'], as_index=False)['quantidade'].sum()


def painel(calendario, catalogo, totais):
    """Passo 4: todas as posições, e o zero só com caixa completo."""
    grade = calendario.merge(catalogo[['id_livro']], how='cross')
    p = grade.merge(totais, how='left', on=['data', 'id_livro'],
                    validate='one_to_one')
    completo = p['caixa'] == 'completo'
    p['y_exemplares'] = p['quantidade'].fillna(0).where(completo).astype('Int64')
    p = p.rename(columns={'data': 'data_alvo'})
    return p[['data_alvo', 'id_livro', 'aberta', 'caixa', 'y_exemplares']]


def atributos(p):
    """Passo 5: a semana anterior de cada livro, sem olhar o dia previsto."""
    y = p.pivot(index='data_alvo', columns='id_livro', values='y_exemplares')
    y = y.astype('float')                      # NaN onde não houve observação
    antes = y.shift(1)                         # só dias estritamente anteriores
    semana = y.shift(7)
    feitas = {
        'lag_7d': semana.fillna(0).astype(int),
        'tem_lag_7d': semana.notna().astype(int),
        'media_7d': antes.rolling(7, min_periods=1).mean().round(4).fillna(0),
        'n_dias_7d': antes.notna().rolling(7, min_periods=1).sum().astype(int),
    }
    longas = [t.stack().rename(nome) for nome, t in feitas.items()]
    a = pd.concat(longas, axis=1).reset_index()
    a['sabado'] = (pd.to_datetime(a['data_alvo']).dt.day_of_week == 5).astype(int)
    return p.merge(a, on=['data_alvo', 'id_livro'], validate='one_to_one')


def particionar(p):
    """Passo 6: treino, validação, teste e o dia a prever."""
    observado = p['y_exemplares'].notna()
    prever = p['data_alvo'] == PREVISAO
    p = p[observado | prever].copy()
    p['parte'] = pd.cut(pd.to_datetime(p['data_alvo']),
                        bins=pd.to_datetime(['2026-05-31', '2026-06-14',
                                             '2026-06-21', '2026-06-28',
                                             '2026-06-29']),
                        labels=['treino', 'validacao', 'teste', 'prever'])
    return p


def conferir(partes):
    """A conferência: cada tabela contra a que preparar.py gravou."""
    for nome in ['treino', 'validacao', 'teste', 'prever']:
        colunas = ['data_alvo', 'id_livro'] + ATRIBUTOS
        if nome != 'prever':
            colunas.append('y_exemplares')
        nosso = partes[partes['parte'] == nome][colunas].reset_index(drop=True)
        ref = pd.read_csv(RAIZ / 'referencia' / f'{nome}.csv',
                          dtype={'data_alvo': str, 'id_livro': str})
        try:
            pd.testing.assert_frame_equal(nosso, ref, check_dtype=False)
            igual = True
        except AssertionError:
            igual = False
        print(f'{nome:9} | {len(nosso):2} linhas | igual à referência: {igual}')


def main():
    passo = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    catalogo, calendario, vendas = ler()
    if passo == 1:
        print('formas:', catalogo.shape, calendario.shape, vendas.shape)
        print(vendas.head(3).to_string(index=False))
        print('tipos:', vendas.dtypes.astype(str).to_dict())
        return
    catalogo, vendas = limpar(catalogo, vendas)
    if passo == 2:
        print('formas depois de drop_duplicates:', catalogo.shape, vendas.shape)
        print('quantidade agora é', vendas['quantidade'].dtype)
        return
    totais = somar(vendas)
    if passo == 3:
        print(totais[totais['data'] == '2026-06-06'].to_string(index=False))
        print('pares com venda:', len(totais),
              '| exemplares:', totais['quantidade'].sum())
        return
    p = painel(calendario, catalogo, totais)
    if passo == 4:
        livro = p[p['id_livro'] == '003']
        print(livro.iloc[[0, 6, 9, 28]].to_string(index=False))
        print('linhas:', len(p), '| zeros observados:', (p['y_exemplares'] == 0).sum())
        return
    p = atributos(p)
    if passo == 5:
        colunas = ['data_alvo', 'id_livro', 'y_exemplares'] + ATRIBUTOS[1:]
        print(p[p['id_livro'] == '001'][colunas].iloc[6:10].to_string(index=False))
        return
    partes = particionar(p)
    if passo == 6:
        print(partes['parte'].value_counts(sort=False).to_dict())
        return
    conferir(partes)


if __name__ == '__main__':
    main()
