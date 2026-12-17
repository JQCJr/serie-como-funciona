import json
import os
import urllib.error
import urllib.request

corpo = {
    "model": "ensaio-1",
    "max_tokens": 5,
    "messages": [{"role": "user", "content": "Oi"}],
}
pedido = urllib.request.Request(
    "http://localhost:8011/modelo",
    data=json.dumps(corpo).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer " + os.environ["FEIRA_CHAVE"],
    },
)
for numero in range(1, 8):
    try:
        with urllib.request.urlopen(pedido, timeout=5) as resposta:
            print(numero, resposta.status)
    except urllib.error.HTTPError as erro:
        espera = erro.headers["Retry-After"]
        print(numero, erro.code, "| o servidor pede", espera, "s de espera")
        break
