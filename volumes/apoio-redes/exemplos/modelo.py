import os
import sys

sys.path.insert(0, ".")
from cliente import pedir

CHAVE = os.environ["FEIRA_CHAVE"]


def perguntar(texto, max_tokens=40):
    mensagens = [{"role": "user", "content": texto}]
    corpo = {"model": "ensaio-1", "max_tokens": max_tokens, "messages": mensagens}
    _, resposta = pedir("POST", "/modelo", corpo, chave=CHAVE)
    return resposta


for pergunta, limite in [("O que há no pavilhão Sul?", 40), ("O que há na feira?", 6)]:
    r = perguntar(pergunta, limite)
    uso = r["usage"]
    print(pergunta)
    print("  ", r["content"][0]["text"])
    print(
        "  ",
        r["stop_reason"],
        "| entrada",
        uso["input_tokens"],
        "| saída",
        uso["output_tokens"],
    )
