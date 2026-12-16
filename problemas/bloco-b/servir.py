"""Solução do problema aberto do bloco B: servir um modelo de 7 bilhões de parâmetros.
Só a biblioteca padrão. Uso: python3 servir.py"""

GIB = 2 ** 30
PARAMS = 7e9
LAYERS, HEADS_KV, DIM, BYTES_KV = 32, 8, 128, 2
CONTEXTO = 4096
RESERVA = 1.5 * GIB
MAQUINAS = {
    "A · computador pessoal": dict(memoria=24 * GIB, banda=120e9, watts=40),
    "B · servidor com uma GPU": dict(memoria=80 * GIB, banda=2000e9, watts=1000),
}

kv_token = 2 * LAYERS * HEADS_KV * DIM * BYTES_KV          # chaves e valores, em todas as layers
kv_conversa = kv_token * CONTEXTO
print(f"cache KV: {kv_token} bytes por token, {kv_conversa / GIB:.2f} GiB por conversa de {CONTEXTO} tokens")

for bits in (16, 4):
    pesos = PARAMS * bits / 8
    print(f"\n--- weights em {bits} bits: {pesos / 1e9:.1f} GB ({pesos / GIB:.2f} GiB)")
    for nome, m in MAQUINAS.items():
        livre = m["memoria"] - pesos - RESERVA
        if livre < 0:
            print(f"{nome}: não cabe; faltam {-livre / GIB:.2f} GiB")
            continue
        conversas = int(livre // kv_conversa)
        teto_um = m["banda"] / pesos
        # Em um passo com k conversas, os weights são lidos uma vez e o cache de cada conversa também.
        k = conversas
        teto_k = m["banda"] / (pesos + k * kv_conversa) * k if k else 0
        print(f"{nome}: cabem {conversas} conversas de {CONTEXTO} tokens | "
              f"teto de {teto_um:.1f} tokens/s com uma | teto de {teto_k:.0f} tokens/s somados com {k}")
        if k:
            energia = m["watts"] / teto_k * 1000        # joules por mil tokens, no teto
            print(f"   energia no teto com {k} conversas: {energia:.0f} J por mil tokens ({energia / 3600:.3f} Wh)")
        energia1 = m["watts"] / teto_um * 1000
        print(f"   energia no teto com uma conversa: {energia1:.0f} J por mil tokens ({energia1 / 3600:.3f} Wh)")

print("\n--- cinquenta usuários ao mesmo tempo, cada um com uma conversa de 4096 tokens")
for bits in (16, 4):
    pesos = PARAMS * bits / 8
    for nome, m in MAQUINAS.items():
        livre = m["memoria"] - pesos - RESERVA
        if livre < 50 * kv_conversa:
            print(f"{bits} bits, {nome}: não cabem 50 conversas")
            continue
        total = m["banda"] / (pesos + 50 * kv_conversa) * 50
        print(f"{bits} bits, {nome}: {total:.0f} tokens/s somados, {total / 50:.1f} por usuário, no teto da banda")
