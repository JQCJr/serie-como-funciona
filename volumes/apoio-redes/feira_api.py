#!/usr/bin/env python3
"""API da feira: servidor de estudo do volume 12 da série Como funciona.

Roda só neste computador e guarda os dados na memória.
Ao encerrar, tudo volta ao início.

    python3 feira_api.py            # porta 8011
    python3 feira_api.py 8050       # outra porta

Encerre com Control + C.
"""

import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

CHAVES = {"feira-escrita-123": "escrita", "feira-leitura-456": "leitura"}
LIMITE_MODELO = 5
CAMPOS = ("hora", "pavilhao", "titulo")


def estado_inicial():
    return {
        "atividades": {
            1: {
                "id": 1,
                "hora": "10h",
                "pavilhao": "Norte",
                "titulo": "Poesia",
            },
            2: {"id": 2, "hora": "10h", "pavilhao": "Sul", "titulo": "Troca"},
            3: {
                "id": 3,
                "hora": "14h",
                "pavilhao": "Norte",
                "titulo": "Autores",
            },
            4: {"id": 4, "hora": "14h", "pavilhao": "Sul", "titulo": "Capas"},
        },
        "proximo": 5,
        "instavel": 0,
        "mensagens": 0,
        "uso": {},
    }


ESTADO = estado_inicial()


class Erro(Exception):
    def __init__(self, status, erro, detalhe, cabecalhos=None):
        self.status, self.erro, self.detalhe, self.cabecalhos = (
            status,
            erro,
            detalhe,
            cabecalhos or {},
        )


class Feira(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    # ---------- resposta
    def responde(self, status, dados=None, cabecalhos=None):
        corpo = b""
        if dados is not None:
            texto = json.dumps(dados, ensure_ascii=False, indent=2) + "\n"
            corpo = texto.encode("utf-8")
        self.send_response_only(status)
        if dados is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        if status != 204: self.send_header("Content-Length", str(len(corpo)))
        for nome, valor in (cabecalhos or {}).items():
            self.send_header(nome, valor)
        self.end_headers()
        self.wfile.write(corpo)
        print(f"{self.command} {self.path} -> {status}", flush=True)

    def log_message(self, *args):
        pass

    # ---------- pedido
    def corpo_json(self):
        tamanho = int(self.headers.get("Content-Length") or 0)
        bruto = self.rfile.read(tamanho)
        try:
            dados = json.loads(bruto.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise Erro(
                400, "json_invalido", "O corpo do pedido não é JSON válido."
            ) from None
        if not isinstance(dados, dict):
            raise Erro(400, "json_invalido", "O corpo deve ser um objeto JSON.")
        return dados

    def exige_chave(self, escrita=False):
        cab = self.headers.get("Authorization", "")
        if not cab.startswith("Bearer "):
            raise Erro(
                401,
                "sem_chave",
                "Envie o cabeçalho Authorization: Bearer seguido da chave.",
                {"WWW-Authenticate": "Bearer"},
            )
        chave = cab[7:].strip()
        if chave not in CHAVES:
            raise Erro(
                401,
                "chave_desconhecida",
                "A chave enviada não existe.",
                {"WWW-Authenticate": "Bearer"},
            )
        if escrita and CHAVES[chave] != "escrita":
            raise Erro(403, "sem_permissao", "Esta chave só permite leitura.")
        return chave

    def atividade(self, texto):
        if not texto.isdigit() or int(texto) not in ESTADO["atividades"]:
            raise Erro(
                404, "nao_encontrada", f"Não há atividade com o id {texto}."
            )
        return ESTADO["atividades"][int(texto)]

    def valida(self, dados):
        for campo in CAMPOS:
            if (
                not isinstance(dados.get(campo), str)
                or not dados[campo].strip()
            ):
                raise Erro(
                    400,
                    "campo_faltando",
                    f"O campo {campo} é obrigatório e deve ser um texto.",
                )
        return {campo: dados[campo].strip() for campo in CAMPOS}

    # ---------- rotas
    def atende(self):
        url = urlsplit(self.path)
        partes = [p for p in url.path.split("/") if p]
        consulta = parse_qs(url.query)
        metodo = self.command
        if not partes:
            if metodo != "GET":
                raise Erro(
                    405,
                    "metodo_nao_permitido",
                    "Este endereço aceita GET.",
                    {"Allow": "GET"},
                )
            return (
                200,
                {
                    "servico": "API da feira",
                    "versao": 1,
                    "recursos": ["/atividades", "/modelo"],
                },
                None,
            )
        if partes == ["atividades"]:
            if metodo == "GET":
                lista = list(ESTADO["atividades"].values())
                for campo in ("pavilhao", "hora"):
                    if campo in consulta:
                        pedido = consulta[campo][0].lower()
                        lista = [a for a in lista if a[campo].lower() == pedido]
                return 200, lista, None
            if metodo == "POST":
                self.exige_chave(escrita=True)
                nova = {
                    "id": ESTADO["proximo"],
                    **self.valida(self.corpo_json()),
                }
                ESTADO["atividades"][nova["id"]] = nova
                ESTADO["proximo"] += 1
                return 201, nova, {"Location": f"/atividades/{nova['id']}"}
            raise Erro(
                405,
                "metodo_nao_permitido",
                "Este endereço aceita GET e POST.",
                {"Allow": "GET, POST"},
            )
        if len(partes) == 2 and partes[0] == "atividades":
            if metodo == "GET":
                return 200, self.atividade(partes[1]), None
            if metodo == "PUT":
                self.exige_chave(escrita=True)
                atual = self.atividade(partes[1])
                atual.update(self.valida(self.corpo_json()))
                return 200, atual, None
            if metodo == "DELETE":
                self.exige_chave(escrita=True)
                del ESTADO["atividades"][self.atividade(partes[1])["id"]]
                return 204, None, None
            raise Erro(
                405,
                "metodo_nao_permitido",
                "Este endereço aceita GET, PUT e DELETE.",
                {"Allow": "GET, PUT, DELETE"},
            )
        if partes == ["modelo"]:
            if metodo != "POST":
                raise Erro(
                    405,
                    "metodo_nao_permitido",
                    "Este endereço aceita POST.",
                    {"Allow": "POST"},
                )
            return self.modelo(self.exige_chave())
        if partes == ["reiniciar"] and metodo == "POST":
            self.exige_chave(escrita=True)
            ESTADO.clear()
            ESTADO.update(estado_inicial())
            return 200, {"situacao": "dados de volta ao início"}, None
        if partes == ["lento"] and metodo == "GET":
            segundos = min(float(consulta.get("s", ["2"])[0]), 10)
            time.sleep(segundos)
            return 200, {"esperou": segundos}, None
        if partes == ["instavel"] and metodo == "GET":
            ESTADO["instavel"] += 1
            if ESTADO["instavel"] % 3:
                raise Erro(
                    503,
                    "indisponivel",
                    "Serviço ocupado. Tente de novo.",
                    {"Retry-After": "1"},
                )
            return (
                200,
                {"tentativa": ESTADO["instavel"], "situacao": "ok"},
                None,
            )
        raise Erro(
            404, "endereco_desconhecido", f"Não há recurso em {url.path}."
        )

    def modelo(self, chave):
        """Serviço com a forma de uma API de modelo de linguagem.

        Não há modelo aqui: a resposta sai de uma regra fixa.
        """
        feitos = ESTADO["uso"].get(chave, 0)
        if feitos >= LIMITE_MODELO:
            raise Erro(
                429,
                "limite_atingido",
                f"Esta chave já fez {LIMITE_MODELO} pedidos ao modelo.",
                {"Retry-After": "30"},
            )
        dados = self.corpo_json()
        if dados.get("model") != "ensaio-1":
            raise Erro(
                400, "modelo_desconhecido", "O campo model deve ser ensaio-1."
            )
        limite = dados.get("max_tokens")
        if (
            not isinstance(limite, int)
            or isinstance(limite, bool)
            or limite < 1
        ):
            raise Erro(
                400,
                "campo_faltando",
                "O campo max_tokens deve ser um inteiro positivo.",
            )
        mensagens = dados.get("messages")
        if (
            not isinstance(mensagens, list)
            or not mensagens
            or not all(isinstance(m, dict) for m in mensagens)
            or mensagens[-1].get("role") != "user"
            or not isinstance(mensagens[-1].get("content"), str)
        ):
            raise Erro(
                400,
                "campo_faltando",
                "O campo messages deve terminar com uma mensagem de role user.",
            )
        pergunta = mensagens[-1]["content"]
        escolhidas = list(ESTADO["atividades"].values())
        for pavilhao in ("Norte", "Sul"):
            if pavilhao.lower() in pergunta.lower():
                escolhidas = [
                    a for a in escolhidas if a["pavilhao"] == pavilhao
                ]
        titulos = ", ".join(a["titulo"] for a in escolhidas)
        frase = f"A agenda tem {len(escolhidas)} atividades para essa pergunta:"
        palavras = f"{frase} {titulos}.".split()
        entrada = sum(len(str(m.get("content", "")).split()) for m in mensagens)
        cortou = len(palavras) > limite
        ESTADO["uso"][chave] = feitos + 1
        ESTADO["mensagens"] += 1
        if dados.get("stream") is True:
            return self.em_pedacos(palavras[:limite], cortou)
        return (
            200,
            {
                "id": f"msg_{ESTADO['mensagens']:04d}",
                "type": "message",
                "role": "assistant",
                "model": "ensaio-1",
                "content": [
                    {"type": "text", "text": " ".join(palavras[:limite])}
                ],
                "stop_reason": "max_tokens" if cortou else "end_turn",
                "usage": {
                    "input_tokens": entrada,
                    "output_tokens": min(len(palavras), limite),
                },
            },
            None,
        )

    def em_pedacos(self, palavras, cortou):
        """Resposta em eventos (text/event-stream): um evento por palavra."""
        self.send_response_only(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        eventos = [("message_start", {"type": "message_start"})]
        for i, palavra in enumerate(palavras):
            texto = palavra if i == 0 else " " + palavra
            delta = {"type": "text_delta", "text": texto}
            eventos.append(
                ("content_block_delta",
                 {"type": "content_block_delta", "delta": delta})
            )
        parada = "max_tokens" if cortou else "end_turn"
        eventos.append(
            ("message_delta",
             {"type": "message_delta", "delta": {"stop_reason": parada},
              "usage": {"output_tokens": len(palavras)}})
        )
        eventos.append(("message_stop", {"type": "message_stop"}))
        for nome, dados in eventos:
            linha = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
            self.wfile.write(f"event: {nome}\ndata: {linha}\n\n".encode("utf-8"))
            self.wfile.flush()
            time.sleep(0.05)
        print(f"{self.command} {self.path} -> 200, em pedaços", flush=True)
        return None, None, None

    def trata(self):
        try:
            status, dados, cabecalhos = self.atende()
        except Erro as e:
            status, cabecalhos = e.status, e.cabecalhos
            dados = {"erro": e.erro, "detalhe": e.detalhe}
        if status is not None:
            self.responde(status, dados, cabecalhos)

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = trata


def main():
    porta = int(sys.argv[1]) if len(sys.argv) > 1 else 8011
    servidor = ThreadingHTTPServer(("localhost", porta), Feira)
    print(
        f"API da feira em http://localhost:{porta}/ (Control + C encerra)",
        flush=True,
    )
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")


if __name__ == "__main__":
    main()
