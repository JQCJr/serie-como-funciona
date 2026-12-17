import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as banco:
    banco.execute("CREATE TABLE compras (nome TEXT, valor INTEGER)")
    itens = [("Café", 650), ("Pão", 350), ("Café", 200)]
    banco.executemany("INSERT INTO compras VALUES (?, ?)", itens)
    sql = ("SELECT nome, SUM(valor) FROM compras "
           "GROUP BY nome ORDER BY nome")
    for nome, total in banco.execute(sql):
        print(nome, total)
