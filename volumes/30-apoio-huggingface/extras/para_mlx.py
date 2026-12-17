"""Os 24 exemplos do LoRA da parte VII no formato que o mlx_lm.lora lê.

Uso: python3 extras/para_mlx.py
Grava dados_mlx/train.jsonl, com os 24 exemplos, e dados_mlx/valid.jsonl, com as quatro
perguntas de teste e as respostas certas. O valid só é medido, nunca treinado.
"""
import json
import sys
import textwrap
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AQUI))
from acervo import ler_acervo  # noqa: E402

INSTRUCAO = "Responda em uma frase, só com base neste regulamento: "
REGRAS = ("A feira abre de segunda a sábado, das 10h às 18h. Aos domingos a feira não "
          "abre. Os livros reservados podem ser retirados na banca até sexta-feira, "
          "às 18h.")
TESTE = [("A feira abre no domingo?", "Não. Aos domingos a feira não abre."),
         ("Até que dia posso retirar um livro reservado?",
          "Até sexta-feira, às 18h, na banca."),
         ("A feira abre às 9h?", "Não. A feira abre às 10h."),
         ("Preciso do comprovante para retirar a reserva?",
          "Sim. A retirada pede o comprovante da reserva.")]


def conversa(regra, pergunta, resposta):
    return {"messages": [{"role": "system", "content": INSTRUCAO + regra},
                         {"role": "user", "content": pergunta},
                         {"role": "assistant", "content": resposta}]}


def main():
    texto = {t["id"]: t["texto"] for t in ler_acervo()}
    linhas = (AQUI / "regras_qa.tsv").read_text(encoding="utf-8").splitlines()[1:]
    treino = [conversa(texto[r], p, c) for r, p, c in (l.split("\t") for l in linhas)]
    valida = [conversa(REGRAS, p, c) for p, c in TESTE]
    destino = AQUI / "dados_mlx"
    destino.mkdir(exist_ok=True)
    for nome, itens in (("train", treino), ("valid", valida)):
        with open(destino / f"{nome}.jsonl", "w", encoding="utf-8") as f:
            for item in itens:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"dados_mlx/{nome}.jsonl | {len(itens)} conversas, uma por linha")
    print("a primeira linha de train.jsonl:")
    print(textwrap.fill(json.dumps(treino[0], ensure_ascii=False), 72,
                        initial_indent="   ", subsequent_indent="   "))


if __name__ == "__main__":
    main()
