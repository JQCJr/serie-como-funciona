"""Serviço da feira para o problema aberto do bloco C. Tem falhas de propósito.
Uso: python3 servico.py   (serve em http://127.0.0.1:8040 até Control-C)

Rotas:
  GET  /livros?autor=Nome   livros de um autor
  POST /entrar              corpo JSON {"usuario": ..., "senha": ...}; devolve um token
"""
import json, sqlite3, sys, traceback, secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs


def banco():
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.executescript("""
        CREATE TABLE livros (titulo TEXT, autor TEXT, preco INTEGER);
        INSERT INTO livros VALUES ('O mapa da praça', 'Ana Lima', 4500),
                                  ('Cálculo sem pressa', 'Rui Faro', 6200),
                                  ('Poemas do porto', 'Ana Lima', 3900);
        CREATE TABLE usuarios (usuario TEXT, senha TEXT, papel TEXT);
        INSERT INTO usuarios VALUES ('bia', 'feira2026', 'caixa'), ('gerencia', 'livro#77', 'gerente');
    """)
    return db


class Servico(BaseHTTPRequestHandler):
    db = None

    def responder(self, status, corpo):
        dados = json.dumps(corpo, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urlparse(self.path)
        if url.path != "/livros":
            return self.responder(404, {"erro": "rota desconhecida"})
        autor = parse_qs(url.query).get("autor", [""])[0]
        try:
            sql = f"SELECT titulo, preco FROM livros WHERE autor = '{autor}'"
            linhas = self.db.execute(sql).fetchall()
            self.responder(200, {"livros": [{"titulo": t, "preco": p} for t, p in linhas]})
        except Exception:
            self.responder(500, {"erro": traceback.format_exc()})

    def do_POST(self):
        if self.path != "/entrar":
            return self.responder(404, {"erro": "rota desconhecida"})
        tamanho = int(self.headers.get("Content-Length", 0))
        pedido = json.loads(self.rfile.read(tamanho))
        linha = self.db.execute("SELECT senha, papel FROM usuarios WHERE usuario = ?", (pedido.get("usuario"),)).fetchone()
        if linha and linha[0] == pedido.get("senha"):
            return self.responder(200, {"token": secrets.token_urlsafe(16), "papel": linha[1]})
        self.responder(401, {"erro": "usuário ou senha errados"})


def criar(porta=8040):
    Servico.db = banco()
    return ThreadingHTTPServer(("127.0.0.1", porta), Servico)


if __name__ == "__main__":
    print("servindo em http://127.0.0.1:8040 | Control-C para parar")
    try:
        criar().serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)
