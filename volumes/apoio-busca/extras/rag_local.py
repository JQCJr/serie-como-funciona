"""O RAG inteiro no computador: busca com um modelo de embeddings e resposta com um
modelo de linguagem pequeno, os dois rodando localmente.

Uso: python3 extras/rag_local.py ["pergunta" ...]
Outro modelo: RAG_GERADOR=Qwen/Qwen2.5-7B-Instruct python3 extras/rag_local.py
Um servidor no formato da API de chat, como o Ollama do volume 31:
python3 extras/rag_local.py --base http://127.0.0.1:11434/v1 --model qwen2.5:7b
Pede: python3 -m pip install sentence-transformers transformers
Na primeira vez, baixa os dois modelos, cerca de 1,5 GB juntos. Com a GPU do Mac
(mps), o modelo que redige roda em 16 bits.
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("HF_HUB_VERBOSITY", "error")
import torch  # noqa: E402
from sentence_transformers import SentenceTransformer  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402
from transformers.utils import logging  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from base import ler_acervo, quebrar  # noqa: E402
from responder import INSTRUCAO, Respondedor  # noqa: E402

logging.set_verbosity_error()
EMBEDDINGS = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
PADRAO = "Qwen/Qwen2.5-0.5B-Instruct"
GERADOR = os.environ.get("RAG_GERADOR", PADRAO)
# a versão exata do modelo padrão; outro modelo vem na versão mais recente
REVISAO = "7ae557604adf67be50417f59c2c2f167def9a775" if GERADOR == PADRAO else None
DISPOSITIVO = "mps" if torch.backends.mps.is_available() else "cpu"
PERGUNTAS = ["Até quando posso buscar o que encomendei?",
             "Tem abatimento para aluno?",
             "Qual é a cotação do dólar hoje?"]


def opcoes(args):
    """Tira --base e --model da linha de comando; o resto são perguntas."""
    base = modelo = None
    resto = []
    it = iter(args)
    for a in it:
        if a == "--base":
            base = next(it)
        elif a == "--model":
            modelo = next(it)
        else:
            resto.append(a)
    return base, modelo, resto


def pelo_servidor(base, modelo, pedido):
    """O mesmo pedido, a um servidor no formato da API de chat."""
    corpo = json.dumps({"model": modelo, "max_tokens": 80, "temperature": 0,
                        "messages": [{"role": "user", "content": pedido}]})
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions",
                                 data=corpo.encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def main():
    base, modelo, perguntas = opcoes(sys.argv[1:])
    acervo = ler_acervo()
    guarda = Respondedor(acervo)       # a recusa de responder.py, antes do modelo
    emb = SentenceTransformer(EMBEDDINGS, device="cpu")
    matriz = emb.encode([t["titulo"] + ". " + t["texto"] for t in acervo],
                        normalize_embeddings=True)
    if not base:
        tok = AutoTokenizer.from_pretrained(GERADOR, revision=REVISAO)
        tipo = torch.float16 if DISPOSITIVO == "mps" else torch.float32
        lm = AutoModelForCausalLM.from_pretrained(GERADOR, revision=REVISAO,
                                                  dtype=tipo).to(DISPOSITIVO).eval()
    for pergunta in perguntas or PERGUNTAS:
        print("P:", pergunta)
        c = guarda.confianca(pergunta)       # a nota da recusa, não a do MiniLM
        if c < guarda.limiar:
            print(f"   recusa: confiança {c:.2f}, abaixo do limiar {guarda.limiar:.2f};",
                  "o modelo não é chamado")
            continue
        print(f"   confiança {c:.2f}, limiar {guarda.limiar:.2f}: passa")
        q = emb.encode([pergunta], normalize_embeddings=True)[0]
        notas = matriz @ q
        melhores = sorted(range(len(acervo)), key=lambda i: -notas[i])[:3]
        trechos = "\n".join(f"[{acervo[i]['id']}] ({acervo[i]['documento']}) "
                            f"{acervo[i]['texto']}" for i in melhores)
        pedido = f"{INSTRUCAO}\n\nTrechos:\n{trechos}\n\nPergunta: {pergunta}"
        t0 = time.perf_counter()
        if base:
            resposta = pelo_servidor(base, modelo, pedido)
        else:
            ids = tok.apply_chat_template([{"role": "user", "content": pedido}],
                                          add_generation_prompt=True,
                                          return_tensors="pt",
                                          return_dict=True)["input_ids"]
            with torch.no_grad():
                saida = lm.generate(ids.to(DISPOSITIVO), max_new_tokens=80,
                                    do_sample=False)
            resposta = tok.decode(saida[0, ids.shape[1]:], skip_special_tokens=True)
        print("   trechos pelo MiniLM:", ", ".join(f"{acervo[i]['id']} {notas[i]:.2f}"
                                       for i in melhores))
        print(quebrar("R: " + resposta.strip(), recuo="   "))
        if base:
            print(f"   {modelo} em {base}: {time.perf_counter() - t0:.1f} s")


if __name__ == "__main__":
    main()
