import json
import sqlite3

con = sqlite3.connect("feira.db")
con.row_factory = sqlite3.Row

linha = con.execute("SELECT id, hora, titulo FROM atividades WHERE id = 5").fetchone()
print(linha["titulo"], linha["hora"], linha.keys())

sql = """
    SELECT a.id, a.hora, p.nome AS pavilhao, a.titulo
    FROM atividades AS a JOIN pavilhoes AS p ON p.id = a.pavilhao_id
    WHERE p.nome = ? ORDER BY a.hora
"""
atividades = [dict(linha) for linha in con.execute(sql, ("Norte",))]
print(json.dumps(atividades[:1], ensure_ascii=False, indent=2))
con.close()
