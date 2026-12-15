import csv
from pathlib import Path
from tempfile import TemporaryDirectory

def exportar(linhas: list[tuple[str, int]], destino: Path):
    if not destino.parent.is_dir():
        raise ValueError(f"a pasta de destino não existe: {destino.parent}")
    with TemporaryDirectory(dir=destino.parent) as pasta:
        rascunho = Path(pasta) / "resumo.csv"
        with rascunho.open("w", encoding="utf-8", newline="") as arq:
            escritor = csv.writer(arq)
            escritor.writerow(["categoria", "centavos"])
            escritor.writerows(linhas)
        rascunho.replace(destino)
