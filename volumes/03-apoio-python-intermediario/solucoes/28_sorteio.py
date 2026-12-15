import random

def simular(semente, dias=5):
    gerador = random.Random(semente)
    return [gerador.choice([0, 480, 960]) for _ in range(dias)]

a = simular(7)
print(a)
print(a == simular(7), a == simular(8))
print(sum(a) / len(a))
