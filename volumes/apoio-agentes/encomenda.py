"""Uma ação com efeito: encomendar exemplares, com aprovação de uma pessoa.

  python3 encomenda.py draft 001 --price 3000
  python3 encomenda.py confirm 001 --quantity 2 --price 3000 --approval CÓDIGO
  python3 encomenda.py list

O rascunho não grava nada. A confirmação grava um pedido em pedidos.json.
Os preços são em centavos, por exemplar.
"""

import argparse
import hashlib
import json
from pathlib import Path
from agente import executar
from feira import ler_catalogo
from motores import por_regras

BASE = Path(__file__).resolve().parent


def codigo(livro, quantidade, total):
    """Identifica uma proposta exata. Mudou um número, mudou o código."""
    return hashlib.sha256(f'{livro}|{quantidade}|{total}'.encode()).hexdigest()[:10]


def ler(registro):
    return json.loads(registro.read_text(encoding='utf-8')) if registro.exists() else {}


def main():
    cli = argparse.ArgumentParser(
        description=__doc__.split('\n')[0], allow_abbrev=False
    )
    cli.add_argument('modo', choices=('draft', 'confirm', 'list'))
    cli.add_argument('livro', nargs='?')
    cli.add_argument('--quantity', dest='quantidade', type=int)
    cli.add_argument('--price', dest='preco', type=int, help='centavos por exemplar')
    cli.add_argument('--approval', dest='aprovacao', help='código mostrado no rascunho')
    cli.add_argument(
        '--orders', dest='registro', type=Path, default=BASE / 'pedidos.json'
    )
    opt = cli.parse_args()
    pedidos = ler(opt.registro)
    if opt.modo == 'list':
        for chave, p in pedidos.items():
            print(
                f"{chave} | livro {p['livro']} | {p['quantidade']} exemplares | "
                f"{p['total']} centavos"
            )
        print(f'{len(pedidos)} pedido(s) registrado(s).')
        return
    if not opt.livro or opt.preco is None or opt.preco <= 0:
        cli.error('Informe o livro e --price em centavos.')
    if opt.modo == 'draft':
        r = executar(
            'cobertura', opt.livro, ler_catalogo(BASE / 'feira.json'), por_regras
        )
        if r['estado'] != 'falta':
            cli.exit(1, f"Nada a encomendar: a cobertura terminou em {r['estado']}.\n")
        falta = r['fatos']['previsao'] - r['fatos']['estoque']
        quantidade = opt.quantidade or falta
        total = quantidade * opt.preco
        print(f'Evidência: {r["mensagem"]}')
        print(
            f'Proposta: {quantidade} exemplar(es) do livro {opt.livro} '
            f'por {total} centavos.'
        )
        print(
            f'Código de aprovação desta proposta: {codigo(opt.livro, quantidade, total)}'
        )
        print('Nada foi gravado. Uma pessoa autorizada confirma com o modo confirm.')
        return
    if not opt.quantidade or not opt.aprovacao:
        cli.error('Para confirmar, informe --quantity, --price e --approval.')
    total = opt.quantidade * opt.preco
    chave = codigo(opt.livro, opt.quantidade, total)
    if chave != opt.aprovacao:
        cli.exit(1, 'A aprovação se refere a outra proposta. Gere um novo rascunho.\n')
    if chave in pedidos:
        print(f'Pedido {chave} já estava registrado. Nada foi gravado de novo.')
        return
    pedidos[chave] = {'livro': opt.livro, 'quantidade': opt.quantidade, 'total': total}
    opt.registro.write_text(
        json.dumps(pedidos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    print(
        f'Pedido {chave} registrado: {opt.quantidade} exemplar(es), {total} centavos.'
    )


if __name__ == '__main__':
    main()
