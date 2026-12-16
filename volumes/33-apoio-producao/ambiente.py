"""O ambiente do serviço: o que está instalado, comparado com o que foi fixado.

Uso: python3 ambiente.py show           (o manifesto desta máquina, em JSON)
     python3 ambiente.py check          (cada biblioteca contra requisitos.txt)
     python3 ambiente.py diff A.json B.json
"""
import argparse
import hashlib
import json
import platform
import sys
from importlib import metadata
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def fixados():
    """Nome e versão de cada linha 'nome==versão' de requisitos.txt."""
    pares = {}
    for linha in (AQUI / 'requisitos.txt').read_text(encoding='utf-8').splitlines():
        linha = linha.split('#')[0].strip()
        if linha:
            nome, _, versao = linha.partition('==')
            pares[nome.strip()] = versao.strip()
    return pares


def instalada(nome):
    try:
        return metadata.version(nome).split('+')[0]   # 2.15.0+cpu conta como 2.15.0
    except metadata.PackageNotFoundError:
        return None


def resumo(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def manifesto():
    import comum
    ficha = json.loads((AQUI / 'modelo-feira' / 'ficha.json').read_text(encoding='utf-8'))
    return {
        'python': platform.python_version(),
        'sistema': f'{platform.system()} {platform.machine()}',
        'bibliotecas': {n: instalada(n) for n in fixados()},
        'modelo_base': {'nome': comum.VETOR[0], 'commit': comum.VETOR[1]},
        'cabeca_sha256': ficha['cabeca']['sha256'],
        'versao_do_modelo': ficha['versao'],
    }


def check():
    falhas = 0
    for nome, quer in fixados().items():
        tem = instalada(nome)
        ok = tem == quer
        falhas += not ok
        print(f'{nome:16s} fixado {quer:8s} | instalado {tem or "nenhum":8s} | '
              f'{"ok" if ok else "DIFERENTE"}')
    print('ambiente igual ao fixado' if not falhas else f'{falhas} diferenças')
    return falhas


def achatar(d, prefixo=''):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from achatar(v, f'{prefixo}{k}.')
        else:
            yield f'{prefixo}{k}', v


def diff(a, b):
    ma = dict(achatar(json.loads(Path(a).read_text(encoding='utf-8'))))
    mb = dict(achatar(json.loads(Path(b).read_text(encoding='utf-8'))))
    iguais = 0
    for chave in sorted(set(ma) | set(mb)):
        if ma.get(chave) == mb.get(chave):
            iguais += 1
        else:
            va, vb = str(ma.get(chave)), str(mb.get(chave))
            if len(va) > 20:
                va, vb = va[:12] + '…', vb[:12] + '…'
            print(f'{chave:26s} {va:14s} -> {vb}')
    print(f'iguais: {iguais} de {len(set(ma) | set(mb))}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('show', 'check', 'diff'))
    cli.add_argument('arquivos', nargs='*')
    opt = cli.parse_args()
    if opt.modo == 'show':
        print(json.dumps(manifesto(), ensure_ascii=False, indent=2))
    elif opt.modo == 'check':
        sys.exit(1 if check() else 0)
    else:
        diff(*opt.arquivos)


if __name__ == '__main__':
    main()
