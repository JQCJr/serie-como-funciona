"""O Qwen do volume no MLX, a biblioteca da Apple, com ou sem o adaptador do mlx_lm.lora.

Uso: python3 extras/com_mlx.py pasta | responder [--adapter PASTA]
Pede: python3 -m pip install "mlx-lm[train]" (só em Mac com Apple Silicon).
pasta mostra onde está o modelo no cache, na versão fixada, para o mlx_lm.lora.
"""
import argparse
import os
import sys
import textwrap

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")

TEXTO = ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from para_mlx import INSTRUCAO, REGRAS, TESTE  # noqa: E402


def pasta():
    from huggingface_hub import snapshot_download
    try:
        return snapshot_download(TEXTO[0], revision=TEXTO[1], local_files_only=True,
                                 allow_patterns=["*.json", "*.safetensors", "*.txt"])
    except Exception:
        sys.exit("modelo fora do cache. Rode antes: python3 hub.py download")


def responder(adaptador):
    from mlx_lm import generate, load
    modelo, tok = load(pasta(), adapter_path=adaptador)
    print("com o adaptador" if adaptador else "sem adaptador")
    for pergunta, _ in TESTE:
        mensagens = [{"role": "system", "content": INSTRUCAO + REGRAS},
                     {"role": "user", "content": pergunta}]
        ids = tok.apply_chat_template(mensagens, add_generation_prompt=True)
        texto = generate(modelo, tok, ids, max_tokens=40)          # sem sampler: greedy
        print("   " + pergunta)
        print(textwrap.fill(" ".join(texto.split()), 72, initial_indent="      -> ",
                            subsequent_indent="         "))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    cli.add_argument("acao", choices=("pasta", "responder"))
    cli.add_argument("--adapter", help="pasta gravada por mlx_lm.lora, em geral adapters")
    opt = cli.parse_args()
    if opt.acao == "pasta":
        print(pasta())
    else:
        responder(opt.adapter)


if __name__ == "__main__":
    main()
