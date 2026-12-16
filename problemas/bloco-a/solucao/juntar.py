"""Junta os arquivos agenda-*.txt da pasta em uma agenda.txt limpa e ordenada.

Uso: python3 juntar.py [pasta]
Cada linha válida tem três campos: horário terminado em h, pavilhão e atividade.
Linhas em branco são ignoradas. Linhas inválidas são relatadas na saída de erro.
O pavilhão é escrito com a primeira letra maiúscula. Linhas repetidas entram uma vez.
Sai com código 1 se alguma linha foi recusada, para que um script perceba."""
import sys
from pathlib import Path

PAVILHOES = {"Norte", "Sul", "Leste"}


def ler(pasta):
    boas, recusadas = set(), 0
    for arquivo in sorted(Path(pasta).glob("agenda-*.txt")):
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if not linha.strip():
                continue
            campos = linha.split()
            if len(campos) != 3:
                print(f"{arquivo.name}, linha {n}: esperava 3 campos, achei {len(campos)}", file=sys.stderr)
                recusadas += 1
                continue
            horario, local, atividade = campos
            local = local.capitalize()
            if not (horario.endswith("h") and horario[:-1].isdigit()):
                print(f"{arquivo.name}, linha {n}: horário {horario!r} sem o formato 10h", file=sys.stderr)
                recusadas += 1
                continue
            if local not in PAVILHOES:
                print(f"{arquivo.name}, linha {n}: pavilhão desconhecido {local!r}", file=sys.stderr)
                recusadas += 1
                continue
            boas.add((int(horario[:-1]), local, atividade))
    return boas, recusadas


def main():
    pasta = sys.argv[1] if len(sys.argv) > 1 else "."
    boas, recusadas = ler(pasta)
    linhas = [f"{h}h {local} {atividade}" for h, local, atividade in sorted(boas)]
    Path(pasta, "agenda.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"agenda.txt: {len(linhas)} atividades; {recusadas} linhas recusadas")
    sys.exit(1 if recusadas else 0)


main()
