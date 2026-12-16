import sqlite3

con = sqlite3.connect("feira.db")
digitado = "nada' OR '1'='1"

# ERRADO: o texto digitado é colado dentro do comando
sql = f"SELECT nome, email FROM pessoas WHERE nome = '{digitado}'"
print(sql)
print("colado:   ", len(con.execute(sql).fetchall()), "linhas")

# CERTO: o comando tem um marcador, e o valor vai à parte
sql = "SELECT nome, email FROM pessoas WHERE nome = ?"
print(sql)
print("parâmetro:", len(con.execute(sql, (digitado,)).fetchall()), "linhas")
print(con.execute(sql, ("Ana Lima",)).fetchall())
con.close()
