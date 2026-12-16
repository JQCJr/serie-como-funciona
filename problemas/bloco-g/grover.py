"""Solução do problema aberto do bloco G: Grover com três qubits.
Só a biblioteca padrão. Uso: python3 grover.py"""
import math

N = 8           # três qubits, oito endereços
ALVO = 5        # o endereço 101

def iterar(amp):
    amp = [-a if i == ALVO else a for i, a in enumerate(amp)]     # oráculo: troca o sinal do alvo
    media = sum(amp) / N
    return [2 * media - a for a in amp]                            # difusão: reflexão em torno da média

amp = [1 / math.sqrt(N)] * N
print("iterações | amplitude do alvo | P(alvo) | P(cada um dos outros)")
for k in range(0, 6):
    p = amp[ALVO] ** 2
    print(f"{k:10d} | {amp[ALVO]:+.4f}            | {p:.4f}  | {amp[0] ** 2:.4f}")
    amp = iterar(amp)

teta = math.asin(1 / math.sqrt(N))
print(f"\nângulo inicial θ = {math.degrees(teta):.2f}°; P(k) = sen²((2k + 1)θ)")
print(f"número ótimo de iterações ≈ π/(4θ) − 1/2 = {math.pi / (4 * teta) - 0.5:.2f} → 2")

# Leitura com erro: cada bit lido é trocado com probabilidade e, de forma independente.
amp = [1 / math.sqrt(N)] * N
for _ in range(2):
    amp = iterar(amp)
prob = [a * a for a in amp]
for e in (0.0, 0.05, 0.10):
    lido = 0.0
    for origem, p in enumerate(prob):
        trocas = bin(origem ^ ALVO).count("1")
        lido += p * (e ** trocas) * ((1 - e) ** (3 - trocas))
    print(f"erro de leitura {e:.2f} por bit: registra 101 com probabilidade {lido:.4f}")
