import sys

sys.path.insert(0, ".")
from agenda_bd import Recusa, apagar, conectar, criar, listar

con = conectar()
print(len(listar(con)), "atividades,", len(listar(con, "Sul")), "no Sul")

numero = criar(con, "17h", "Leste", "Sarau")
print("criada a atividade", numero)

for tentativa in [("17h", "Leste", "Sarau"), ("17h", "Oeste", "Sarau")]:
    try:
        criar(con, *tentativa)
    except Recusa as recusa:
        print("recusa:", recusa)

try:
    apagar(con, 1)
except Recusa as recusa:
    print("recusa:", recusa)
print("apagou a", numero, "?", apagar(con, numero))
con.close()
