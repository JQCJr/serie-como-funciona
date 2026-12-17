from pathlib import Path

caminho = Path("lembrete_aula.txt")
caminho.write_text("Comprar pão", encoding="utf-8")
texto = caminho.read_text(encoding="utf-8")
print(texto)
