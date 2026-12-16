import sqlite3

con = sqlite3.connect("feira.db")


def quantas():
    return con.execute("SELECT count(*) FROM pessoas").fetchone()[0]


print("antes:", quantas())
novas = [("Duda Reis", "duda@exemplo.com"), ("Ana L.", "ana@exemplo.com")]
try:
    with con:
        for nome, email in novas:
            con.execute(
                "INSERT INTO pessoas (nome, email) VALUES (?, ?)", (nome, email)
            )
except sqlite3.IntegrityError as erro:
    print("recusado:", erro)
print("depois do bloco recusado:", quantas())

with con:
    cursor = con.execute("INSERT INTO pessoas (nome, email) VALUES (?, ?)", novas[0])
print("id criado:", cursor.lastrowid, "| agora:", quantas())
con.close()
