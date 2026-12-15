"""Repita os sete casos várias vezes com um modelo e resuma o que aconteceu.

  python3 medir.py --model qwen2.5:3b --runs 20 --time
  python3 medir.py --mock instavel --runs 20

Com --mock, quem responde é uma persona do serviço de ensaio (ensaio.py),
que não é um modelo de linguagem. Serve para ver a tabela antes de instalar um.
"""

import argparse
import json
import time
from pathlib import Path
from avaliar import CASOS, rodar_caso
from feira import ler_catalogo
from motores import com_ollama

BASE = Path(__file__).resolve().parent


def main():
    cli = argparse.ArgumentParser(
        description=__doc__.split('\n')[0], allow_abbrev=False
    )
    quem = cli.add_mutually_exclusive_group(required=True)
    quem.add_argument('--model', dest='modelo', help='modelo instalado no Ollama')
    quem.add_argument('--mock', dest='ensaio', help='persona do serviço de ensaio')
    cli.add_argument('--api', choices=('format', 'tools'), default='format')
    cli.add_argument('--runs', dest='repeticoes', type=int, default=5)
    cli.add_argument('--port', dest='porta', type=int, default=11434)
    cli.add_argument(
        '--time', dest='tempo', action='store_true', help='medir a duração'
    )
    cli.add_argument('--output', dest='saida', type=Path, help='gravar em JSON')
    opt = cli.parse_args()
    servidor = None
    if opt.ensaio:
        import ensaio

        servidor = ensaio.iniciar()
        opt.porta = servidor.server_port
    base = ler_catalogo(BASE / 'feira.json')
    registros = []
    print(
        'caso | acertos | rodadas (mín–média–máx) | recusas | trajetórias distintas'
        + (' | segundos (média)' if opt.tempo else '')
    )
    total_ok = total = 0
    for caso in CASOS:
        acertos, rodadas, recusas, caminhos, duracoes = 0, [], 0, set(), []
        for n in range(opt.repeticoes):
            nome = f'ensaio:{opt.ensaio}@{n}' if opt.ensaio else opt.modelo
            inicio = time.perf_counter()
            r, ok = rodar_caso(caso, base, com_ollama(nome, opt.api, opt.porta))
            duracoes.append(time.perf_counter() - inicio)
            acertos += ok
            rodadas.append(len(r['eventos']))
            recusas += sum('recusa' in e for e in r['eventos'])
            caminhos.add(' > '.join(e.get('acao', 'recusada') for e in r['eventos']))
            registros.append({'caso': caso[0], 'repeticao': n, 'acerto': ok, **r})
        media = sum(rodadas) / len(rodadas)
        linha = (
            f'{caso[0]} | {acertos}/{opt.repeticoes} | '
            f'{min(rodadas)}–{media:.1f}–{max(rodadas)}'
            f' | {recusas} | {len(caminhos)}'
        )
        if opt.tempo:
            linha += f' | {sum(duracoes) / len(duracoes):.1f}'
        print(linha)
        total_ok += acertos
        total += opt.repeticoes
    print(
        f'Total: {total_ok}/{total} execuções concluídas com o estado e os fatos esperados.'
    )
    if servidor:
        servidor.shutdown()
    if opt.saida:
        opt.saida.write_text(
            json.dumps(registros, ensure_ascii=False, indent=1), encoding='utf-8'
        )
        print('Execuções gravadas em', opt.saida.name)


if __name__ == '__main__':
    main()
