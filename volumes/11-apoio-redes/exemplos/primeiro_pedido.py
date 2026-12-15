import json
import urllib.request

with urllib.request.urlopen(
    "http://localhost:8011/atividades?pavilhao=Sul", timeout=5
) as resposta:
    print(resposta.status, resposta.headers["Content-Type"])
    atividades = json.loads(resposta.read().decode("utf-8"))

for a in atividades:
    print(a["hora"], a["titulo"])
