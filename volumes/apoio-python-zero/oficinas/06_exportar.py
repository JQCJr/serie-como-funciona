import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from campos_csv import ler_compras

pasta = Path(__file__).parent
destino = pasta / "selecionados.csv"
try:
    compras = ler_compras(pasta / "compras_exemplo.csv")
except (ValueError, OSError) as erro:
    raise SystemExit(str(erro))

with TemporaryDirectory(dir=pasta) as auxiliar:
    temporario = Path(auxiliar) / destino.name
    with temporario.open("w", encoding="utf-8", newline="") as saida:
        campos = ["descricao", "centavos"]
        escritor = csv.DictWriter(saida, fieldnames=campos)
        escritor.writeheader()
        for compra in compras:
            if compra["centavos"] >= 480:
                escritor.writerow(compra)
    temporario.replace(destino)
