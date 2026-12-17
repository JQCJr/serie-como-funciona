"""Um cliente da API de chat no formato da OpenAI, só com a biblioteca padrão.

Uso: python3 cliente.py ask "pergunta" [--base URL] [--model NOME]
     python3 cliente.py demo | context
     python3 cliente.py load [--requests 4] [--base URL]
     python3 cliente.py long [--base URL] [--model NOME]   (o pedido de 536 tokens
     do context, mandado a outro servidor, para ver o que ele faz com o excesso)
--base: http://127.0.0.1:8080/v1 (servidor.py, llama-server, mlx_lm.server)
        ou http://127.0.0.1:11434/v1 (Ollama).
demo e context sobem o servidor.py numa porta livre, fazem os pedidos e o encerram.
"""

import argparse
import json
import textwrap
import threading
import time
import urllib.request

REGRAS = (
    "A feira abre de segunda a sábado, das 10h às 18h. Aos domingos a feira não "
    "abre. Os livros reservados podem ser retirados na banca até sexta-feira, "
    "às 18h."
)
INSTRUCAO = "Responda em uma frase, só com base neste regulamento: "


def perguntar(base, modelo, mensagens, max_tokens=40, temperatura=0):
    corpo = json.dumps(
        {
            "model": modelo,
            "messages": mensagens,
            "max_tokens": max_tokens,
            "temperature": temperatura,
        }
    ).encode("utf-8")
    pedido = urllib.request.Request(
        base.rstrip("/") + "/chat/completions",
        data=corpo,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(pedido, timeout=600) as r:
        resposta = json.load(r)
    return resposta, time.perf_counter() - t0


def mostrar(resposta):
    escolha = resposta["choices"][0]
    uso = resposta["usage"]
    texto = " ".join(escolha["message"]["content"].split())
    print(
        textwrap.fill(
            texto, 72, initial_indent="   -> ", subsequent_indent="      "
        )
    )
    print(
        f"   tokens: {uso['prompt_tokens']} na conversa, "
        f"{uso['completion_tokens']} na "
        f"resposta | fim: {escolha['finish_reason']}"
        + (
            f" | cortados do começo: {resposta['tokens_cortados']}"
            if resposta.get("tokens_cortados")
            else ""
        )
    )
    if resposta.get("inicio_lido"):
        print(f"   o modelo começou a ler em: {resposta['inicio_lido'].strip()!r}")


def conversa(pergunta, recheio=0):
    avisos = " ".join(
        f"Aviso {n}: a banca {n} vende livros usados de várias editoras."
        for n in range(1, recheio + 1)
    )
    sistema = INSTRUCAO + REGRAS + (" " + avisos if avisos else "")
    return [
        {"role": "system", "content": sistema},
        {"role": "user", "content": pergunta},
    ]


def com_servidor(contexto, tarefa):
    import servidor

    s = servidor.iniciar(0, contexto)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{s.server_address[1]}/v1"
    try:
        tarefa(base)
    finally:
        s.shutdown()


def demo(base):
    with urllib.request.urlopen(base + "/models") as r:
        print("GET /v1/models:", [m["id"] for m in json.load(r)["data"]])
    for pergunta in (
        "A feira abre no domingo?",
        "Até que dia posso retirar um livro reservado?",
    ):
        print("POST /v1/chat/completions:", pergunta)
        mostrar(perguntar(base, "qwen2.5-0.5b-instruct", conversa(pergunta))[0])


def contexto():
    pergunta = "Até que dia posso retirar um livro reservado?"
    for limite in (4096, 256):
        print(
            f"contexto de {limite} tokens; o regulamento, 20 avisos e a pergunta:"
        )
        com_servidor(
            limite,
            lambda base: mostrar(
                perguntar(base, "qwen2.5-0.5b-instruct", conversa(pergunta, 20))[0]
            ),
        )


def carga(base, modelo, n):
    """n pedidos ao mesmo tempo: quanto cada um esperou do envio até a resposta."""
    from concurrent.futures import ThreadPoolExecutor

    perguntas = ["A feira abre no domingo?", "A feira abre às 9h?",
                 "Até que dia posso retirar um livro reservado?",
                 "Preciso do comprovante para retirar a reserva?"]
    pedidos = [conversa(perguntas[k % len(perguntas)]) for k in range(n)]
    perguntar(base, modelo, pedidos[0], max_tokens=24)  # aquece o modelo
    sozinho = perguntar(base, modelo, pedidos[0], max_tokens=24)[1]
    with ThreadPoolExecutor(n) as fila:
        tempos = sorted(fila.map(lambda m: perguntar(base, modelo, m, 24)[1],
                                 pedidos))
    print(f"um pedido sozinho: {sozinho:.1f} s")
    print(f"{n} pedidos ao mesmo tempo, do mais rápido ao mais lento:")
    print("   " + " | ".join(f"{t:.1f} s" for t in tempos))


def longo(base, modelo):
    """O pedido longo do context a um servidor qualquer: a resposta, ou o erro."""
    import urllib.error

    try:
        resposta, segundos = perguntar(
            base, modelo,
            conversa("Até que dia posso retirar um livro reservado?", 20))
    except urllib.error.HTTPError as e:
        corpo = e.read().decode("utf-8", "replace")
        try:
            corpo = json.loads(corpo)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        print(f"{modelo} em {base}: erro {e.code}")
        print(textwrap.fill(str(corpo), 76, initial_indent="   ",
                            subsequent_indent="   "))
        return
    print(f"{resposta['model']} em {base}, {segundos:.1f} s")
    mostrar(resposta)


def main():
    cli = argparse.ArgumentParser(
        description=__doc__.split("\n")[0], allow_abbrev=False
    )
    cli.add_argument("acao", choices=("ask", "demo", "context", "load", "long"))
    cli.add_argument("pergunta", nargs="?", default="A feira abre no domingo?")
    cli.add_argument("--base", default="http://127.0.0.1:8080/v1")
    cli.add_argument("--model", dest="modelo", default="qwen2.5-0.5b-instruct")
    cli.add_argument("--requests", dest="n", type=int, default=4)
    opt = cli.parse_args()
    if opt.acao == "ask":
        resposta, segundos = perguntar(opt.base, opt.modelo, conversa(opt.pergunta))
        print(f"{resposta['model']} em {opt.base}, {segundos:.1f} s")
        mostrar(resposta)
    elif opt.acao == "load":
        carga(opt.base, opt.modelo, opt.n)
    elif opt.acao == "long":
        longo(opt.base, opt.modelo)
    elif opt.acao == "demo":
        com_servidor(32768, demo)
    else:
        contexto()


if __name__ == "__main__":
    main()
