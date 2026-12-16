import csv

with open("dados/catalogo.csv", encoding="utf-8", newline="") as f:
    primeira = next(csv.DictReader(f))
print(primeira["id_livro"], primeira["titulo"])
