#!/usr/bin/env python3
"""Roda SQL em um banco SQLite e mostra o resultado em colunas.

    python3 sql.py "SELECT titulo FROM atividades;"
    python3 sql.py -f sql/criar_feira.sql
    python3 sql.py -b outro.db "SELECT 1;"

Sem -b, o banco é o arquivo feira.db da pasta atual.
As chaves estrangeiras ficam ligadas, e cada comando é gravado ao terminar,
a menos que venha entre BEGIN e COMMIT.
"""

import sqlite3
import sys


def comandos(texto):
    """Separa um texto em comandos SQL, cada um terminado por ponto e vírgula."""
    atual = ""
    for linha in texto.splitlines(keepends=True):
        if not atual.strip() and linha.strip().startswith("--"):
            continue
        for caractere in linha:
            atual += caractere
            if caractere == ";" and sqlite3.complete_statement(atual):
                yield atual.strip()
                atual = ""
    if atual.strip():
        yield atual.strip()


def mostra(colunas, linhas):
    celulas = [["NULL" if v is None else str(v) for v in linha] for linha in linhas]
    larguras = [len(c) for c in colunas]
    for linha in celulas:
        larguras = [max(a, len(v)) for a, v in zip(larguras, linha)]
    for linha in [colunas, ["-" * n for n in larguras]] + celulas:
        print("  ".join(v.ljust(n) for v, n in zip(linha, larguras)).rstrip())
    if not celulas:
        print("(nenhuma linha)")


def main(args):
    banco = "feira.db"
    if args[:1] == ["-b"]:
        banco, args = args[1], args[2:]
    if args[:1] == ["-f"]:
        with open(args[1], encoding="utf-8") as arquivo:
            texto = arquivo.read()
    elif len(args) == 1:
        texto = args[0]
    else:
        print(__doc__.strip())
        return 2
    con = sqlite3.connect(banco, isolation_level=None)
    con.execute("PRAGMA foreign_keys = ON")
    primeiro = True
    try:
        for comando in comandos(texto):
            cursor = con.execute(comando)
            if cursor.description:
                if not primeiro:
                    print()
                colunas = [c[0] for c in cursor.description]
                linhas = cursor.fetchall()
                if comando.upper().startswith("EXPLAIN QUERY PLAN"):
                    colunas, linhas = ["plano"], [linha[-1:] for linha in linhas]
                mostra(colunas, linhas)
                primeiro = False
            elif comando.split()[0].upper() in ("INSERT", "UPDATE", "DELETE"):
                n = cursor.rowcount
                print(f"({n} linha afetada)" if n == 1 else f"({n} linhas afetadas)")
                primeiro = False
    except sqlite3.Error as erro:
        if con.in_transaction:
            con.rollback()
        print("Erro:", erro)
        return 1
    finally:
        con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
