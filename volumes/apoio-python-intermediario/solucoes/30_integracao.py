from pathlib import Path
from tempfile import TemporaryDirectory

def gravar(textos, destino):
    total = sum(int(item) for item in textos)
    destino.write_text(str(total), encoding="utf-8")

with TemporaryDirectory() as pasta:
    saida = Path(pasta) / "total.txt"
    gravar(["650", "350"], saida)
    anterior = saida.read_bytes()
    try:
        gravar(["480", "seis"], saida)
    except ValueError:
        print(saida.read_bytes() == anterior)
    else:
        print(saida.read_text(encoding="utf-8"))
