import json

for ruim in (
    '{"hora": "16h",}',
    "{'hora': '16h'}",
    '{"hora": 16h}',
    '{"ok": True}',
):
    try:
        json.loads(ruim)
    except json.JSONDecodeError as erro:
        print(f"{ruim:<18} inválido na posição {erro.pos}")
