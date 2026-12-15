import sqlite3

con = sqlite3.connect("feira.db")
cursor = con.execute(
    "SELECT hora, titulo FROM atividades WHERE vagas >= 40 ORDER BY id"
)
print(cursor.fetchall())

for hora, titulo in con.execute(
    "SELECT hora, titulo FROM atividades ORDER BY id LIMIT 2"
):
    print(hora, titulo)

total = con.execute("SELECT count(*) FROM atividades").fetchone()[0]
print(total, "atividades")
con.close()
