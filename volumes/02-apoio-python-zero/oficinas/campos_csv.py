import csv

def ler_compras(caminho):
    compras = []
    with caminho.open(encoding="utf-8-sig", newline="") as entrada:
        leitor = csv.DictReader(entrada, strict=True)
        try:
            campos = leitor.fieldnames or []
            if sorted(campos) != ["centavos", "descricao"]:
                raise ValueError(f"Linha 1: cabeçalho inválido {campos!r}")
            for item in leitor:
                n = leitor.line_num
                nome, texto = item["descricao"], item["centavos"]
                if None in item or not (nome or "").strip():
                    raise ValueError(f"Linha {n}: registro inválido {item!r}")
                try:
                    valor = int(texto)
                except (TypeError, ValueError):
                    aviso = f"Linha {n}: centavos inválidos {texto!r}"
                    raise ValueError(aviso) from None
                if valor <= 0:
                    raise ValueError(f"Linha {n}: valor deve ser positivo {texto!r}")
                compras.append({"descricao": nome, "centavos": valor})
        except csv.Error as erro:
            aviso = f"CSV malformado após a linha {leitor.line_num}: {erro}"
            raise ValueError(aviso) from None
    return compras
