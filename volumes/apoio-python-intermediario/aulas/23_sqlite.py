import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as banco:
    banco.execute("CREATE TABLE compras (nome TEXT, valor INTEGER)")
    banco.executemany("INSERT INTO compras VALUES (?, ?)",
                      [("Café", 650), ("Pão", 350), ("Livro", 900)])
    sql = "SELECT nome FROM compras WHERE valor >= ? ORDER BY nome"
    for (nome,) in banco.execute(sql, (650,)):
        print(nome)
