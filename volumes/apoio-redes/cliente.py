#!/usr/bin/env python3
"""Cliente da API da feira, com a biblioteca padrão do Python 3.

    python3 cliente.py listar
    python3 cliente.py listar --pavilhao Sul
    python3 cliente.py criar 16h Sul Cordel
    python3 cliente.py apagar 5

A chave de escrita vem da variável de ambiente FEIRA_CHAVE.
O endereço vem de FEIRA_URL.
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("FEIRA_URL", "http://localhost:8011")


class Falha(Exception):
    """Pedido que não deu certo, com uma frase para quem usa o programa."""


def pedir(
    metodo, caminho, dados=None, chave=None, limite=5, tentativas=1, espera=0.2
):
    """Faz um pedido e devolve (status, dados). Repete depois de um 503."""
    cabecalhos = {"Accept": "application/json"}
    corpo = None
    if dados is not None:
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        cabecalhos["Content-Type"] = "application/json; charset=utf-8"
    if chave:
        cabecalhos["Authorization"] = "Bearer " + chave
    pedido = urllib.request.Request(
        BASE + caminho, data=corpo, headers=cabecalhos, method=metodo
    )
    for tentativa in range(1, tentativas + 1):
        try:
            with urllib.request.urlopen(pedido, timeout=limite) as resposta:
                texto = resposta.read().decode("utf-8")
                return resposta.status, json.loads(texto) if texto else None
        except urllib.error.HTTPError as erro:
            if erro.code == 503 and metodo != "POST" and tentativa < tentativas:
                time.sleep(espera * tentativa)
                continue
            texto = erro.read().decode("utf-8")
            try:
                detalhe = json.loads(texto)["detalhe"]
            except (ValueError, KeyError, TypeError):
                detalhe = texto.strip() or erro.reason
            raise Falha(
                f"O servidor respondeu {erro.code}: {detalhe}"
            ) from None
        except TimeoutError:
            raise Falha(f"O servidor não respondeu em {limite} s.") from None
        except urllib.error.URLError as erro:
            if isinstance(erro.reason, TimeoutError):
                raise Falha(
                    f"O servidor não respondeu em {limite} s."
                ) from None
            raise Falha(
                f"Sem conexão com {BASE}. O servidor está ligado?"
            ) from None
    raise Falha("Sem resposta depois das tentativas.")


def listar(args):
    consulta = ""
    if args.pavilhao:
        consulta = "?" + urllib.parse.urlencode({"pavilhao": args.pavilhao})
    _, atividades = pedir("GET", "/atividades" + consulta)
    for a in atividades:
        print(f"{a['id']:>2}  {a['hora']}  {a['pavilhao']:<6} {a['titulo']}")
    print(f"{len(atividades)} atividades")


def criar(args):
    chave = os.environ.get("FEIRA_CHAVE")
    if not chave:
        raise Falha("Defina a variável FEIRA_CHAVE com a chave de escrita.")
    status, nova = pedir(
        "POST",
        "/atividades",
        {"hora": args.hora, "pavilhao": args.pavilhao, "titulo": args.titulo},
        chave,
    )
    print(f"{status}: atividade {nova['id']} criada")


def apagar(args):
    chave = os.environ.get("FEIRA_CHAVE")
    if not chave:
        raise Falha("Defina a variável FEIRA_CHAVE com a chave de escrita.")
    status, _ = pedir("DELETE", f"/atividades/{args.id}", chave=chave)
    print(f"{status}: atividade {args.id} apagada")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="cliente", description="Cliente da API da feira."
    )
    s = p.add_subparsers(dest="comando", required=True)
    q = s.add_parser("listar", help="mostra as atividades")
    q.add_argument("--pavilhao")
    q.set_defaults(f=listar)
    q = s.add_parser("criar", help="cria uma atividade")
    q.add_argument("hora")
    q.add_argument("pavilhao")
    q.add_argument("titulo")
    q.set_defaults(f=criar)
    q = s.add_parser("apagar", help="apaga uma atividade")
    q.add_argument("id", type=int)
    q.set_defaults(f=apagar)
    args = p.parse_args(argv)
    try:
        args.f(args)
    except Falha as falha:
        print(f"Erro: {falha}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
