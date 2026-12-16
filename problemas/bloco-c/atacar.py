"""Mostra as falhas do servico.py e confere que o servico_corrigido.py as fecha.
Uso: python3 atacar.py   (sobe os dois serviços em portas livres de 127.0.0.1; não usa a rede)"""
import http.client, json, threading
from urllib.parse import quote
import servico, servico_corrigido


def subir(modulo):
    srv = modulo.criar(0)                       # porta 0: o sistema escolhe uma livre
    srv.handle_error = lambda *args: None       # não imprime no terminal os erros do servidor
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def pedir(porta, metodo, caminho, corpo=None, cabecalhos=None, espera=5):
    c = http.client.HTTPConnection("127.0.0.1", porta, timeout=espera)
    try:
        c.request(metodo, caminho, body=corpo.encode() if corpo else None, headers=cabecalhos or {})
        r = c.getresponse()
        return r.status, r.read().decode()
    except TimeoutError:
        return None, f"sem resposta em {espera} s"
    except (OSError, http.client.HTTPException) as erro:
        return None, type(erro).__name__


def entrar(porta, usuario, senha):
    return pedir(porta, "POST", "/entrar", json.dumps({"usuario": usuario, "senha": senha}))[0]


def ataques(porta):
    res = {}
    s, t = pedir(porta, "GET", "/livros?autor=" + quote("x' UNION SELECT usuario, senha FROM usuarios --"))
    res["1 · injeção de SQL"] = "200, devolve as senhas" if "feira2026" in t else f"{s}, lista vazia"
    s, t = pedir(porta, "GET", "/livros?autor=" + quote("'"))
    res["2 · aspa solta no autor"] = f"{s}, devolve o traceback" if "Traceback" in t else f"{s}, lista vazia"
    codigos = [entrar(porta, "bia", f"chute{i}") for i in range(1, 8)]
    res["3 · sete senhas erradas"] = (f"bloqueia no chute {codigos.index(429) + 1}" if 429 in codigos
                                      else "responde aos 7, sem bloqueio")
    s, t = pedir(porta, "POST", "/entrar", "x" * 100, {"Content-Length": "100000000"}, espera=3)
    res["4 · anuncia corpo de 100 MB"] = f"{s}, recusa" if s else f"fica esperando ({t})"
    s, t = pedir(porta, "POST", "/entrar", "isto não é JSON")
    res["5 · corpo que não é JSON"] = f"{s}" if s else f"derruba a conexão ({t})"
    res["6 · senha certa (gerencia)"] = f"{entrar(porta, 'gerencia', 'livro#77')}"
    return res


a, b = ataques(subir(servico)), ataques(subir(servico_corrigido))
print(f"{'teste':29s} | {'servico.py':38s} | servico_corrigido.py")
print("-" * 29 + "-+-" + "-" * 38 + "-+-" + "-" * 20)
for k in a:
    print(f"{k:29s} | {a[k]:38s} | {b[k]}")
