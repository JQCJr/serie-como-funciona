from collections import Counter, defaultdict

itens = [("Café", 650), ("Ônibus", 480), ("Café", 350)]
visitas = Counter(nome for nome, valor in itens)
totais = defaultdict(int)
for nome, valor in itens:
    totais[nome] += valor
print(visitas["Café"], totais["Café"])
print(visitas["Livro"])
