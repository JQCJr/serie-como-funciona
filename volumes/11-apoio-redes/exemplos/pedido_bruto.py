import socket

pedido = (
    "GET /atividades/1 HTTP/1.1\r\n"
    "Host: localhost:8011\r\n"
    "Connection: close\r\n"
    "\r\n"
)
with socket.create_connection(("localhost", 8011), timeout=5) as conexao:
    conexao.sendall(pedido.encode("ascii"))
    resposta = b""
    while True:
        bloco = conexao.recv(4096)
        if not bloco:
            break
        resposta += bloco
print(resposta.decode("utf-8").replace("\r\n", "\n").rstrip())
