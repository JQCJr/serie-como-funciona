"""O registro das decisões: uma linha por encomenda, encadeada pelo resumo SHA-256.

Uso: python3 registro.py write          (grava registro.jsonl com as 12 semanas)
     python3 registro.py verify         (confere a cadeia inteira)
     python3 registro.py tamper         (altera uma linha numa cópia e confere)
     python3 registro.py trace S05E015  (reconstitui uma decisão a partir da linha)
     python3 registro.py anchor         (guarda fora o resumo de cada semana)
     python3 registro.py rewrite        (refaz a cadeia depois de alterar uma linha)
Cada linha guarda o resumo da anterior. Mudar uma linha muda o seu resumo, e a
linha seguinte deixa de conferir: a alteração aparece, mesmo sem o valor original.
"""

import argparse
import hashlib
import json
from pathlib import Path

from comum import LIMIAR, VERSAO, pontuar, todas

AQUI = Path(__file__).resolve().parent
ARQUIVO = AQUI / 'registro.jsonl'
ANCORAS = AQUI / 'ancoras.txt'        # na feira, um e-mail semanal para a dona
INICIO = '0' * 64


def resumo(linha):
    """O SHA-256 da linha sem o próprio resumo, com as chaves em ordem fixa."""
    corpo = {k: v for k, v in linha.items() if k != 'resumo'}
    texto = json.dumps(corpo, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(texto.encode('utf-8')).hexdigest()


def linha_de(e, anterior):
    linha = {
        'id': e['id'], 'semana': e['semana'], 'versao': VERSAO, 'limiar': LIMIAR,
        'entradas': {k: e[k] for k in ('paginas', 'site', 'tecnico')},
        'pontuacao': e['pontuacao'],
        'decisao': 'sinal' if e['sinal'] else 'sem sinal',
        'motivo': 'controle' if e['controle'] else 'modelo',
        'anterior': anterior,
    }
    linha['resumo'] = resumo(linha)
    return linha


def gravar(caminho=ARQUIVO):
    anterior = INICIO
    with caminho.open('w', encoding='utf-8') as f:
        for e in todas():
            linha = linha_de(e, anterior)
            f.write(json.dumps(linha, ensure_ascii=False) + '\n')
            anterior = linha['resumo']
    return anterior


def conferir(caminho=ARQUIVO):
    """Devolve (linhas conferidas, número da primeira linha que falhou ou None)."""
    anterior = INICIO
    linhas = caminho.read_text(encoding='utf-8').splitlines()
    for n, texto in enumerate(linhas, 1):
        linha = json.loads(texto)
        if linha['anterior'] != anterior or linha['resumo'] != resumo(linha):
            return n - 1, n
        anterior = linha['resumo']
    return len(linhas), None


def modo_write():
    ultimo = gravar()
    n = len(ARQUIVO.read_text(encoding='utf-8').splitlines())
    print(f'registro.jsonl | {n} linhas | último resumo {ultimo[:16]}…')


def modo_verify():
    ok, falha = conferir()
    print(f'conferidas {ok} linhas | ' + ('cadeia íntegra' if falha is None
                                          else f'falha na linha {falha}'))


def modo_tamper():
    copia = AQUI / 'registro-alterado.jsonl'
    linhas = ARQUIVO.read_text(encoding='utf-8').splitlines()
    alvo = 415
    linha = json.loads(linhas[alvo - 1])
    print(f"linha {alvo} | {linha['id']} | decisão era {linha['decisao']}")
    linha['decisao'] = 'sem sinal' if linha['decisao'] == 'sinal' else 'sinal'
    linhas[alvo - 1] = json.dumps(linha, ensure_ascii=False)
    copia.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    ok, falha = conferir(copia)
    print(f"cópia alterada para {linha['decisao']} | conferidas {ok} | "
          f'falha na linha {falha}')
    linha['resumo'] = resumo(linha)          # quem altera recalcula o resumo
    linhas[alvo - 1] = json.dumps(linha, ensure_ascii=False)
    copia.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    ok, falha = conferir(copia)
    print(f'com o resumo recalculado | conferidas {ok} | falha na linha {falha}')
    copia.unlink()


def ancoras(linhas):
    """O resumo da última linha de cada semana."""
    ultimo = {}
    for texto in linhas:
        linha = json.loads(texto)
        ultimo[linha['semana']] = linha['resumo']
    return ultimo


def modo_anchor():
    ultimo = ancoras(ARQUIVO.read_text(encoding='utf-8').splitlines())
    ANCORAS.write_text(''.join(f'semana {n} | {r}\n' for n, r in ultimo.items()),
                       encoding='utf-8')
    n = max(ultimo)
    print(f'ancoras.txt | {len(ultimo)} semanas | semana {n}: {ultimo[n][:16]}…')


def modo_rewrite():
    guardadas = {}
    for texto in ANCORAS.read_text(encoding='utf-8').splitlines():
        semana, resumo_ = texto.split(' | ')
        guardadas[int(semana.split()[1])] = resumo_
    linhas = [json.loads(t) for t in
              ARQUIVO.read_text(encoding='utf-8').splitlines()]
    alvo = 415
    linha = linhas[alvo - 1]
    linha['decisao'] = 'sem sinal' if linha['decisao'] == 'sinal' else 'sinal'
    anterior = linhas[alvo - 2]['resumo']
    for linha in linhas[alvo - 1:]:          # quem altera refaz a cadeia inteira
        linha['anterior'] = anterior
        linha['resumo'] = anterior = resumo(linha)
    copia = AQUI / 'registro-refeito.jsonl'
    textos = [json.dumps(linha, ensure_ascii=False) for linha in linhas]
    copia.write_text('\n'.join(textos) + '\n', encoding='utf-8')
    ok, falha = conferir(copia)
    print(f'linha {alvo} alterada e cadeia refeita | conferidas {ok} | '
          + ('cadeia íntegra' if falha is None else f'falha na linha {falha}'))
    refeitas = ancoras(textos)
    erradas = [n for n in guardadas if guardadas[n] != refeitas[n]]
    resultado = (f'conferem as semanas 1 a {erradas[0] - 1} | a semana '
                 f'{erradas[0]} não confere' if erradas else 'todas conferem')
    print(f'âncoras guardadas fora | {len(guardadas)} semanas | {resultado}')
    copia.unlink()


def modo_trace(ident):
    for texto in ARQUIVO.read_text(encoding='utf-8').splitlines():
        linha = json.loads(texto)
        if linha['id'] == ident:
            break
    else:
        raise SystemExit(f'{ident} não está no registro')
    for campo in ('id', 'semana', 'versao', 'limiar', 'entradas', 'pontuacao',
                  'decisao', 'motivo'):
        print(f'{campo:9s} | {linha[campo]}')
    refeita = round(pontuar(linha['entradas']), 3)
    igual = refeita == linha['pontuacao']
    print(f'pontuação refeita com {VERSAO} | {refeita} | '
          + ('igual à registrada' if igual else 'DIFERENTE'))


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    cli.add_argument('modo', choices=('write', 'verify', 'tamper', 'trace',
                                      'anchor', 'rewrite'))
    cli.add_argument('id', nargs='?')
    opt = cli.parse_args()
    if opt.modo == 'trace':
        return modo_trace(opt.id or 'S05E015')
    modos = {'write': modo_write, 'verify': modo_verify, 'tamper': modo_tamper,
             'anchor': modo_anchor, 'rewrite': modo_rewrite}
    modos[opt.modo]()


if __name__ == '__main__':
    main()
