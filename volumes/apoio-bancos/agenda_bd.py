"""A agenda da feira guardada em um banco SQLite.

Três funções escondem o SQL do restante do programa, como a função pedir
escondia o HTTP no volume 12.
"""

import sqlite3


class Recusa(Exception):
    """Operação que o banco não aceitou, com uma frase para mostrar."""


def conectar(caminho="feira.db"):
    con = sqlite3.connect(caminho)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def listar(con, pavilhao=None):
    sql = """
        SELECT a.id, a.hora, p.nome AS pavilhao, a.titulo
        FROM atividades AS a JOIN pavilhoes AS p ON p.id = a.pavilhao_id
    """
    valores = ()
    if pavilhao:
        sql += " WHERE p.nome = ?"
        valores = (pavilhao,)
    return [dict(linha) for linha in con.execute(sql + " ORDER BY a.id", valores)]


def criar(con, hora, pavilhao, titulo):
    achado = con.execute(
        "SELECT id FROM pavilhoes WHERE nome = ?", (pavilhao,)
    ).fetchone()
    if achado is None:
        raise Recusa(f"Não há pavilhão chamado {pavilhao}.")
    try:
        with con:
            cursor = con.execute(
                "INSERT INTO atividades (hora, pavilhao_id, titulo) VALUES (?, ?, ?)",
                (hora, achado["id"], titulo),
            )
    except sqlite3.IntegrityError as erro:
        if "UNIQUE" not in str(erro):  # outra regra do banco, não a repetição
            raise Recusa(f"O banco recusou a atividade: {erro}.") from None
        frase = f"Já existe {titulo} às {hora} no pavilhão {pavilhao}."
        raise Recusa(frase) from None
    return cursor.lastrowid


def apagar(con, numero):
    try:
        with con:
            cursor = con.execute("DELETE FROM atividades WHERE id = ?", (numero,))
    except sqlite3.IntegrityError:
        raise Recusa(f"A atividade {numero} tem inscrições.") from None
    return cursor.rowcount == 1
