import urllib.error
import urllib.request

enderecos = [
    "http://localhost:8011/atividades/99",
    "http://localhost:8011/lento?s=2",
    "http://localhost:8099/atividades",
]
for url in enderecos:
    try:
        with urllib.request.urlopen(url, timeout=0.5) as resposta:
            print(resposta.status, "resposta normal")
    except urllib.error.HTTPError as erro:
        print(erro.code, "HTTPError: houve resposta, com status de erro")
    except TimeoutError:
        print("---", "TimeoutError: a resposta não chegou a tempo")
    except urllib.error.URLError as erro:
        print("---", "URLError: sem conexão |", type(erro.reason).__name__)
