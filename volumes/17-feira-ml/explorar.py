"""Experimentos SQL de leitura. Execute: python3 explorar.py joins"""

import argparse
import sqlite3
from pathlib import Path
from preparar import ler

ESQUEMAS = {
    'catalogo': ['id_livro', 'titulo', 'genero'],
    'vendas': ['id_evento', 'data', 'id_livro', 'quantidade'],
    'calendario': ['data', 'aberta', 'caixa'],
}
CONSULTAS = {
    'keys': """SELECT id_livro, COUNT(*) AS linhas
FROM catalogo GROUP BY id_livro ORDER BY id_livro""",
    'events': """SELECT id_evento, COUNT(*) AS ocorrencias FROM vendas
GROUP BY id_evento HAVING COUNT(*) > 1 ORDER BY id_evento""",
    'joins': """WITH v AS (SELECT DISTINCT * FROM vendas),
c AS (SELECT DISTINCT * FROM catalogo),
conflitos AS (
    SELECT id_evento FROM v GROUP BY id_evento HAVING COUNT(*) > 1
),
etapas(etapa, linhas, unidades) AS (
    SELECT 'linhas distintas de vendas', COUNT(*), SUM(quantidade) FROM v
    UNION ALL
    SELECT 'catálogo bruto', COUNT(*), SUM(quantidade)
    FROM v JOIN catalogo USING (id_livro)
    UNION ALL
    SELECT 'catálogo com linhas distintas', COUNT(*), SUM(quantidade)
    FROM v JOIN c USING (id_livro)
)
SELECT etapa, linhas, unidades, (SELECT COUNT(*) FROM conflitos) AS ids_em_conflito
FROM etapas""",
    'daily': """WITH v AS (SELECT DISTINCT * FROM vendas)
SELECT data, id_livro, SUM(quantidade) AS exemplares
FROM v WHERE data = '2026-06-01' GROUP BY data, id_livro ORDER BY id_livro""",
    'coverage': """SELECT caixa, COUNT(*) AS dias
FROM calendario GROUP BY caixa ORDER BY caixa""",
    'grid': """WITH livros AS (SELECT DISTINCT id_livro FROM catalogo),
grade AS (SELECT data, id_livro, caixa FROM calendario CROSS JOIN livros),
v AS (SELECT DISTINCT * FROM vendas),
totais AS (
    SELECT data, id_livro, SUM(quantidade) AS soma FROM v GROUP BY data, id_livro
)
SELECT g.data, g.id_livro, g.caixa,
       CASE WHEN g.caixa = 'completo' THEN COALESCE(t.soma, 0) END AS y
FROM grade AS g LEFT JOIN totais AS t USING (data, id_livro)
WHERE g.id_livro = '003'
  AND g.data IN ('2026-06-01', '2026-06-07', '2026-06-10', '2026-06-29')
ORDER BY g.data""",
}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('consulta', choices=CONSULTAS)
    cli.add_argument(
        '--input', dest='entrada', type=Path, default=Path(__file__).resolve().parent / 'dados'
    )
    args = cli.parse_args()
    with sqlite3.connect(':memory:') as db:
        for nome, campos in ESQUEMAS.items():
            # Guarde a grafia original para comparar versões antes da soma.
            defs = [c + ' TEXT' for c in campos]
            db.execute(f'CREATE TABLE {nome} ({", ".join(defs)})')
            vals = [
                tuple(row[c] for c in campos)
                for row in ler(args.entrada, nome, campos)
            ]
            marcas = ', '.join('?' for c in campos)
            db.executemany(f'INSERT INTO {nome} VALUES ({marcas})', vals)
        consulta = CONSULTAS[args.consulta]
        print(consulta)
        resultado = db.execute(consulta)
        print(' | '.join(c[0] for c in resultado.description))
        for row in resultado:
            print(' | '.join('(vazio)' if v is None else str(v) for v in row))


if __name__ == '__main__':
    main()
