import random

gerador = random.Random(11)
print([gerador.randint(1, 6) for _ in range(5)])
outro = random.Random(11)
print([outro.randint(1, 6) for _ in range(5)])
precos = [650, 480, 350, 900]
print(gerador.choice(precos), gerador.sample(precos, 2))
