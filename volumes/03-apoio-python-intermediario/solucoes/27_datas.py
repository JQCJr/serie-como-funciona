from datetime import date

compras = [("2026-03-02", 650), ("2026-03-30", 480), ("2026-04-01", 900)]
por_mes = {}
for texto, valor in compras:
    dia = date.fromisoformat(texto)
    chave = (dia.year, dia.month)
    por_mes[chave] = por_mes.get(chave, 0) + valor
for (ano, mes), total in sorted(por_mes.items()):
    print(f"{mes:02d}/{ano}: {total}")
try:
    date.fromisoformat("2026-02-30")
except ValueError:
    print("data inválida")
