from datetime import date, timedelta

compra = date.fromisoformat("2026-03-02")
vencimento = compra + timedelta(days=30)
print(vencimento.isoformat())
print(vencimento.strftime("%d/%m/%Y"), vencimento.weekday())
print((vencimento - compra).days, compra < vencimento)
