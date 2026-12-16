"""Servidor de estudo: entrega os arquivos da pasta e recebe o POST de /inscricao."""
import sys
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

RAIZ = Path(__file__).resolve().parent.parent

class Feira(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(RAIZ), **kwargs)

    def do_POST(self):
        if self.path != "/inscricao":
            self.send_error(404)
            return
        tamanho = int(self.headers.get("Content-Length", 0))
        dados = parse_qs(self.rfile.read(tamanho).decode("utf-8"))
        nome = escape(dados.get("nome", [""])[0])
        oficina = escape(dados.get("oficina", [""])[0])
        pagina = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Inscrição recebida</title></head>
<body><main><h1>Inscrição recebida</h1>
<p>Nome: {nome}. Oficina: {oficina}.</p>
<p><a href="/apoio/inscricao.html">Voltar</a></p></main></body></html>"""
        corpo = pagina.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

if __name__ == "__main__":
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Abra http://localhost:{porta}/apoio/inscricao.html (Control + C encerra)")
    ThreadingHTTPServer(("localhost", porta), Feira).serve_forever()
