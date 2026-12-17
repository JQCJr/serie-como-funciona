"""Um servidor no formato da API de chat da OpenAI, com o Qwen do volume 30.

Só a biblioteca padrão e o transformers. O Ollama, o llama-server e o mlx_lm.server
falam o mesmo formato.

Uso: python3 servidor.py [--port 8080] [--context N]
Escuta só em 127.0.0.1: nenhum outro computador da rede alcança o servidor.
--context limita os tokens da conversa; o excesso sai do começo, sem aviso.
"""

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import comum

NOME = "qwen2.5-0.5b-instruct"


class Modelo:
    def __init__(self, contexto):
        pasta = comum.pasta(comum.TEXTO)
        self.tok = AutoTokenizer.from_pretrained(pasta)
        self.rede = AutoModelForCausalLM.from_pretrained(
            pasta, dtype=torch.float32
        ).eval()
        self.contexto = contexto
        self.trava = Lock()  # um pedido por vez no modelo

    def responder(self, mensagens, max_tokens, temperatura, semente=7):
        ids = self.tok.apply_chat_template(
            mensagens,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )["input_ids"]
        cortados = max(0, ids.shape[1] - self.contexto)
        ids = ids[:, cortados:]  # o começo da conversa some
        opcoes = dict(max_new_tokens=max_tokens, do_sample=temperatura > 0)
        if temperatura > 0:
            opcoes["temperature"] = temperatura
        with self.trava, torch.no_grad():
            torch.manual_seed(semente)  # o mesmo pedido, a mesma resposta
            saida = self.rede.generate(
                ids, attention_mask=torch.ones_like(ids), **opcoes
            )
        novos = saida[0, ids.shape[1] :]
        texto = self.tok.decode(novos, skip_special_tokens=True).strip()
        fim = (
            "length"
            if len(novos) >= max_tokens and novos[-1] != self.tok.eos_token_id
            else "stop"
        )
        uso = {
            "prompt_tokens": ids.shape[1],
            "completion_tokens": len(novos),
            "total_tokens": ids.shape[1] + len(novos),
        }
        inicio = self.tok.decode(ids[0, :16]) if cortados else ""
        return texto, fim, uso, cortados, inicio

    def aos_pedacos(self, mensagens, max_tokens, temperatura, semente=7):
        """Os pedaços do texto à medida que o modelo gera, para "stream": true."""
        from threading import Thread

        from transformers import TextIteratorStreamer

        ids = self.tok.apply_chat_template(
            mensagens,
            add_generation_prompt=True,
            return_tensors="pt",
            return_dict=True,
        )["input_ids"][:, -self.contexto :]
        fluxo = TextIteratorStreamer(
            self.tok, skip_prompt=True, skip_special_tokens=True
        )
        opcoes = dict(
            max_new_tokens=max_tokens, do_sample=temperatura > 0, streamer=fluxo
        )
        if temperatura > 0:
            opcoes["temperature"] = temperatura
        with self.trava:
            torch.manual_seed(semente)
            gerar = Thread(
                target=self.rede.generate,
                args=(ids,),
                kwargs=dict(attention_mask=torch.ones_like(ids), **opcoes),
            )
            gerar.start()
            for pedaco in fluxo:
                if pedaco:
                    yield pedaco
            gerar.join()


def criar(modelo):
    class Pedido(BaseHTTPRequestHandler):
        def log_message(self, *args):  # sem uma linha por pedido no Terminal
            pass

        def enviar(self, codigo, corpo):
            dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(codigo)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def em_pedacos(self, modelo, pedido, mensagens):
            """Server-sent events: um data: por pedaço e, no fim, [DONE]."""
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.end_headers()
            pedacos = modelo.aos_pedacos(
                mensagens,
                int(pedido.get("max_tokens", 64)),
                float(pedido.get("temperature", 0)),
                int(pedido.get("seed", 7)),
            )
            for pedaco in pedacos:
                corpo = {"choices": [{"index": 0, "delta": {"content": pedaco}}]}
                self.wfile.write(f"data: {json.dumps(corpo)}\n\n".encode("utf-8"))
                self.wfile.flush()
            fim = {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}
            self.wfile.write(
                f"data: {json.dumps(fim)}\n\ndata: [DONE]\n\n".encode()
            )

        def do_GET(self):
            if self.path == "/v1/models":
                self.enviar(
                    200,
                    {"object": "list", "data": [{"id": NOME, "object": "model"}]},
                )
            else:
                self.enviar(404, {"error": {"message": "caminho desconhecido"}})

        def do_POST(self):
            if self.path != "/v1/chat/completions":
                return self.enviar(
                    404, {"error": {"message": "caminho desconhecido"}}
                )
            try:
                pedido = json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                )
                mensagens = pedido["messages"]
            except (ValueError, KeyError, TypeError):
                return self.enviar(
                    400, {"error": {"message": "JSON sem o campo messages"}}
                )
            if pedido.get("stream"):
                return self.em_pedacos(modelo, pedido, mensagens)
            texto, fim, uso, cortados, inicio = modelo.responder(
                mensagens,
                int(pedido.get("max_tokens", 64)),
                float(pedido.get("temperature", 0)),
                int(pedido.get("seed", 7)),
            )
            self.enviar(
                200,
                {
                    "id": f"chat-{time.time_ns()}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": NOME,
                    "choices": [
                        {
                            "index": 0,
                            "finish_reason": fim,
                            "message": {"role": "assistant", "content": texto},
                        }
                    ],
                    "usage": uso,
                    # dois campos fora do formato, só deste servidor: o corte
                    "tokens_cortados": cortados,
                    "inicio_lido": inicio,
                },
            )

    return Pedido


def iniciar(porta=8080, contexto=32768):
    """Cria o servidor em 127.0.0.1; porta 0 escolhe uma porta livre."""
    return ThreadingHTTPServer(("127.0.0.1", porta), criar(Modelo(contexto)))


def main():
    cli = argparse.ArgumentParser(
        description=__doc__.split("\n")[0], allow_abbrev=False
    )
    cli.add_argument("--port", dest="porta", type=int, default=8080)
    cli.add_argument("--context", dest="contexto", type=int, default=32768)
    opt = cli.parse_args()
    servidor = iniciar(opt.porta, opt.contexto)
    print(f"servindo {NOME} em http://127.0.0.1:{opt.porta}/v1 (Ctrl-C encerra)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
