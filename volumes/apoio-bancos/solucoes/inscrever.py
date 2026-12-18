"""Desafio 2: inscreve uma pessoa em uma atividade, se houver vaga."""

import sqlite3
import sys


def inscrever(con, email, titulo):
    pessoa = con.execute("SELECT id FROM pessoas WHERE email = ?", (email,)).fetchone()
    atividades = con.execute(
        "SELECT id, vagas FROM atividades WHERE titulo = ?", (titulo,)
    ).fetchall()
    if pessoa is None or not atividades:
        return "pessoa ou atividade não encontrada"
    if len(atividades) > 1:
        return f"há {len(atividades)} sessões com esse título"
    atividade = atividades[0]
    try:
        with con:  # a transação começa: o que vem abaixo vale junto, ou nada
            con.execute(
                "INSERT INTO inscricoes VALUES (?, ?)", (pessoa[0], atividade[0])
            )
            feitas = con.execute(
                "SELECT count(*) FROM inscricoes WHERE atividade_id = ?",
                (atividade[0],),
            ).fetchone()[0]
            if atividade[1] is not None and feitas > atividade[1]:
                raise ValueError("atividade lotada")
        # a transação acabou: com uma exceção acima, o with desfez o INSERT
    except sqlite3.IntegrityError as erro:
        if "FOREIGN KEY" in str(erro):  # a pessoa ou a atividade sumiu no meio
            return "pessoa ou atividade não existe mais"
        return "já estava inscrita"
    except ValueError as erro:
        return str(erro)
    return f"inscrição feita, {feitas} no total"


if __name__ == "__main__":
    con = sqlite3.connect("feira.db")
    con.execute("PRAGMA foreign_keys = ON")
    print(inscrever(con, sys.argv[1], sys.argv[2]))
    con.close()
