from pathlib import Path

nota = Path("nota_aula.txt")
nota.write_text("manhã", encoding="utf-8")
texto = nota.read_text(encoding="utf-8")
print(len(texto))
