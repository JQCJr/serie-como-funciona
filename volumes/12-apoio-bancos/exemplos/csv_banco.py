import csv
import sqlite3

con = sqlite3.connect("feira.db")

with open("pessoas_novas.csv", newline="", encoding="utf-8") as arquivo:
    pessoas = [(p["nome"], p["email"]) for p in csv.DictReader(arquivo)]
with con:
    con.executemany("INSERT INTO pessoas (nome, email) VALUES (?, ?)", pessoas)
print("importadas:", len(pessoas))

sql = """
    SELECT p.nome, count(i.atividade_id) AS inscricoes
    FROM pessoas AS p LEFT JOIN inscricoes AS i ON i.pessoa_id = p.id
    GROUP BY p.id ORDER BY inscricoes DESC, p.nome
"""
cursor = con.execute(sql)
with open("relatorio.csv", "w", newline="", encoding="utf-8") as arquivo:
    escritor = csv.writer(arquivo)
    escritor.writerow([coluna[0] for coluna in cursor.description])
    escritor.writerows(cursor)
con.close()
