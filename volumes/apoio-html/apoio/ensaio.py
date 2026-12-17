"""Serviço de ensaio: entrega os arquivos da pasta e imita o /api/chat do Ollama."""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

def responder(mensagens):
    perguntas = sum(1 for m in mensagens if m["role"] == "user")
    palavras = len(mensagens[-1]["content"].split())
    return (f"Ensaio: pergunta {perguntas}, com {palavras} palavras. "
            "Um modelo de verdade responderia aqui.")

class Ensaio(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(RAIZ), **kwargs)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        tamanho = int(self.headers.get("Content-Length", 0))
        pedido = json.loads(self.rfile.read(tamanho))
        texto = responder(pedido["messages"])
        resposta = {"model": pedido.get("model", ""), "done": True,
                    "message": {"role": "assistant", "content": texto}}
        corpo = json.dumps(resposta, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

if __name__ == "__main__":
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Abra http://localhost:{porta}/apoio/conversa.html")
    print("Control + C encerra")
    ThreadingHTTPServer(("localhost", porta), Ensaio).serve_forever()
