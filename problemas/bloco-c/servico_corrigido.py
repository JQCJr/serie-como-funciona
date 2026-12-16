"""O serviço do problema aberto do bloco C, com as falhas fechadas. Ver SOLUCAO.md.
Uso: python3 servico_corrigido.py   (serve em http://127.0.0.1:8041 até Control-C)"""
import hashlib, hmac, json, os, sqlite3, sys, time, secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

LIMITE_CORPO = 2048          # bytes
TENTATIVAS = 5               # erros seguidos por usuário antes do bloqueio
BLOQUEIO = 60                # segundos
SCRYPT_N = 2 ** 17           # 128 MiB por tentativa, como recomenda o volume 13


def resumo_senha(senha, sal):
    return hashlib.scrypt(senha.encode(), salt=sal, n=SCRYPT_N, r=8, p=1, maxmem=2 ** 28, dklen=32)


def banco():
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.executescript("""
        CREATE TABLE livros (titulo TEXT, autor TEXT, preco INTEGER);
        INSERT INTO livros VALUES ('O mapa da praça', 'Ana Lima', 4500),
                                  ('Cálculo sem pressa', 'Rui Faro', 6200),
                                  ('Poemas do porto', 'Ana Lima', 3900);
        CREATE TABLE usuarios (usuario TEXT, sal BLOB, resumo BLOB, papel TEXT);
    """)
    for usuario, senha, papel in (("bia", "feira2026", "caixa"), ("gerencia", "livro#77", "gerente")):
        sal = os.urandom(16)
        db.execute("INSERT INTO usuarios VALUES (?, ?, ?, ?)", (usuario, sal, resumo_senha(senha, sal), papel))
    return db


class Servico(BaseHTTPRequestHandler):
    timeout = 10             # segundos de espera por um cliente lento; depois a conexão fecha
    db = None
    erros = {}               # usuário -> (erros seguidos, instante do último)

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
            linhas = self.db.execute("SELECT titulo, preco FROM livros WHERE autor = ?", (autor,)).fetchall()
        except sqlite3.Error:
            return self.responder(500, {"erro": "falha interna"})
        self.responder(200, {"livros": [{"titulo": t, "preco": p} for t, p in linhas]})

    def do_POST(self):
        if self.path != "/entrar":
            return self.responder(404, {"erro": "rota desconhecida"})
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.responder(400, {"erro": "Content-Length inválido"})
        if tamanho > LIMITE_CORPO:
            return self.responder(413, {"erro": f"corpo maior que {LIMITE_CORPO} bytes"})
        try:
            pedido = json.loads(self.rfile.read(tamanho))
            usuario, senha = str(pedido["usuario"]), str(pedido["senha"])
        except (ValueError, KeyError, TypeError):
            return self.responder(400, {"erro": "esperava JSON com usuario e senha"})
        n, quando = self.erros.get(usuario, (0, 0.0))
        if n >= TENTATIVAS and time.time() - quando < BLOQUEIO:
            return self.responder(429, {"erro": "muitas tentativas; espere um minuto"})
        linha = self.db.execute("SELECT sal, resumo, papel FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
        sal = linha[0] if linha else b"\0" * 16
        certo = resumo_senha(senha, sal)
        if linha and hmac.compare_digest(certo, linha[1]):
            self.erros.pop(usuario, None)
            return self.responder(200, {"token": secrets.token_urlsafe(16), "papel": linha[2]})
        self.erros[usuario] = (n + 1, time.time())
        self.responder(401, {"erro": "usuário ou senha errados"})


def criar(porta=8041):
    Servico.db = banco()
    Servico.erros = {}
    return ThreadingHTTPServer(("127.0.0.1", porta), Servico)


if __name__ == "__main__":
    print("servindo em http://127.0.0.1:8041 | Control-C para parar")
    try:
        criar().serve_forever()
    except KeyboardInterrupt:
        sys.exit(0)
