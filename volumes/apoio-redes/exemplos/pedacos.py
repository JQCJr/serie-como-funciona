import json
import os
import sys
import urllib.request

sys.path.insert(0, ".")
from cliente import BASE

CHAVE = os.environ["FEIRA_CHAVE"]
pergunta = {"role": "user", "content": "O que há no pavilhão Sul?"}
corpo = {"model": "ensaio-1", "max_tokens": 40, "stream": True,
         "messages": [pergunta]}
cabecalhos = {"Content-Type": "application/json",
              "Authorization": "Bearer " + CHAVE}
dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
pedido = urllib.request.Request(BASE + "/modelo", dados, cabecalhos)
pedacos = 0
with urllib.request.urlopen(pedido, timeout=10) as resposta:
    for linha in resposta:
        linha = linha.decode("utf-8").strip()
        if not linha.startswith("data: "):
            continue
        evento = json.loads(linha[len("data: "):])
        if evento["type"] == "content_block_delta":
            print(evento["delta"]["text"], end="", flush=True)
            pedacos += 1
        elif evento["type"] == "message_delta":
            parada = evento["delta"]["stop_reason"]
print()
print(f"{pedacos} pedaços | {parada}")
