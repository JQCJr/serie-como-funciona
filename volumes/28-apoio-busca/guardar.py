"""Guarda trechos e vetores em um arquivo SQLite e busca a partir dele."""

import sqlite3
import struct
import sys

from base import RAIZ, ler_acervo, termos
from densa import Densa

ARQUIVO = RAIZ / "saida" / "acervo.db"


def criar():
    acervo = ler_acervo(revogados=True)
    modelo = Densa(acervo)
    ARQUIVO.parent.mkdir(exist_ok=True)
    if ARQUIVO.exists():
        ARQUIVO.unlink()
    con = sqlite3.connect(ARQUIVO)
    con.execute("CREATE TABLE trechos (id TEXT PRIMARY KEY, documento TEXT, situacao TEXT,"
                " titulo TEXT, texto TEXT, vetor BLOB)")
    for t, v in zip(acervo, modelo.matriz):
        em_bytes = struct.pack(f"{len(v)}f", *v)
        con.execute("INSERT INTO trechos VALUES (?, ?, ?, ?, ?, ?)",
                    (t["id"], t["documento"], t["situacao"], t["titulo"], t["texto"], em_bytes))
    con.commit()
    return con, modelo


def buscar(con, modelo, pergunta, situacao="vigente", n=3):
    q = modelo.vetor(termos(pergunta))
    consulta = "SELECT id, texto, vetor FROM trechos WHERE situacao = ?"
    linhas = con.execute(consulta, (situacao,)).fetchall()
    pontuados = []
    for ident, texto, blob in linhas:
        v = struct.unpack(f"{len(blob) // 4}f", blob)
        pontuados.append((sum(a * b for a, b in zip(q, v)), ident, texto))
    return sorted(pontuados, reverse=True)[:n]


if __name__ == "__main__":
    con, modelo = criar()
    total, bytes_vetor = con.execute("SELECT COUNT(*), SUM(LENGTH(vetor)) FROM trechos").fetchone()
    print("trechos gravados |", total, "| bytes de vetores |", bytes_vetor, "| por trecho |", bytes_vetor // total)
    for situacao, n in con.execute("SELECT situacao, COUNT(*) FROM trechos GROUP BY situacao ORDER BY situacao"):
        print(f"{situacao} | {n}")
    pergunta = " ".join(sys.argv[1:]) or "Posso levar meu cachorro?"
    print("pergunta |", pergunta)
    for pontos, ident, texto in buscar(con, modelo, pergunta):
        print(f"  {ident} | {pontos:.4f} | {texto[:60]}")
