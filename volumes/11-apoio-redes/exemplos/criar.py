import json
import os
import urllib.request

nova = {"hora": "16h", "pavilhao": "Sul", "titulo": "Cordel"}
pedido = urllib.request.Request(
    "http://localhost:8011/atividades",
    data=json.dumps(nova).encode("utf-8"),
    headers={
        "Content-Type": "application/json; charset=utf-8",
        "Authorization": "Bearer " + os.environ["FEIRA_CHAVE"],
    },
    method="POST",
)
with urllib.request.urlopen(pedido, timeout=5) as resposta:
    print(resposta.status, resposta.headers["Location"])
    print(json.loads(resposta.read().decode("utf-8")))
