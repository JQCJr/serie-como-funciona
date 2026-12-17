lancamentos = [("Alimentação", 650), ("Transporte", 480),
               ("Alimentação", 350)]
totais = {}
for categoria, centavos in lancamentos:
    anterior = totais.get(categoria, 0)
    totais[categoria] = anterior + centavos

for categoria in sorted(totais):
    print(categoria, totais[categoria])
