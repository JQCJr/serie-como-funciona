"""O Hub e o cache: o que há em um repositório de modelo, o que se baixa, onde fica e como fica.

Uso: python3 hub.py info | download | cache | offline
info e download usam a internet. cache e offline, não.
"""
import argparse
import fnmatch
import hashlib
import os
import subprocess
import sys
from pathlib import Path

import comum


def tamanho(n):
    for unidade, base in (('GB', 1e9), ('MB', 1e6), ('kB', 1e3)):
        if n >= base:
            return f'{n / base:.1f} {unidade}'
    return f'{n} B'


def baixa(nome):
    return any(fnmatch.fnmatch(nome, p) for p in comum.ARQUIVOS)


def info():
    from huggingface_hub import HfApi
    api = HfApi()
    for nome, commit in (comum.TEXTO, comum.VETOR):
        dados = api.model_info(nome, revision=commit, files_metadata=True)
        licenca = (dados.card_data or {}).get('license')
        print(f'{nome}')
        print(f'   commit {dados.sha[:12]} | licença {licenca} | {len(dados.siblings)} arquivos')
        total = 0
        for f in sorted(dados.siblings, key=lambda s: s.rfilename):
            if f.rfilename.startswith('.'):
                continue
            marca = 'baixa' if baixa(f.rfilename) else '-'
            total += f.size if baixa(f.rfilename) else 0
            print(f'   {marca:5s} {f.rfilename:42s} {tamanho(f.size):>9s}')
        print(f'   a baixar: {tamanho(total)}')


def download():
    for modelo in (comum.TEXTO, comum.VETOR):
        p = Path(comum.pasta(modelo, rede=True))
        n = sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
        print(f'{modelo[0]} | {tamanho(n)} no cache')
    print('pasta do cache:', str(Path(p).parents[2]).replace(str(Path.home()), '~'))


def git_blob(dados):
    """O identificador que o git dá a um arquivo: SHA-1 de 'blob', o tamanho e o conteúdo."""
    return hashlib.sha1(b'blob ' + str(len(dados)).encode() + b'\0' + dados).hexdigest()


def cache():
    snap = Path(comum.pasta(comum.VETOR))
    repo = snap.parents[1]
    print('repositório no cache:')
    print('  ', repo.name)
    print('refs/main ->', (repo / 'refs' / 'main').read_text().strip()[:12], '| a pasta do commit em snapshots/')
    print('arquivo | aponta para o blob | como o nome do blob foi calculado')
    for f in sorted(snap.rglob('*')):
        if f.is_dir() or not baixa(str(f.relative_to(snap))):
            continue
        blob = Path(os.readlink(f)).name
        dados = f.read_bytes()
        if hashlib.sha256(dados).hexdigest() == blob:
            como = 'SHA-256 do conteúdo'
        elif git_blob(dados) == blob:
            como = 'SHA-1 do git'
        else:
            como = 'outro'
        print(f'{str(f.relative_to(snap)):33s} | {blob[:12]}… ({len(blob)} letras) | {como}')


def offline():
    codigo = ("import comum; from transformers import AutoTokenizer; "
              "t = AutoTokenizer.from_pretrained(comum.pasta(comum.VETOR)); print('tokenizer carregado:', len(t), 'tokens')")
    outro = ("import comum; comum.pasta(('sentence-transformers/all-MiniLM-L6-v2', 'main'))")
    ambiente = dict(os.environ, HF_HUB_OFFLINE='1')
    for rotulo, cod in (('modelo que está no cache', codigo), ('modelo que nunca foi baixado', outro)):
        r = subprocess.run([sys.executable, '-c', cod], env=ambiente, capture_output=True, text=True, cwd=Path(__file__).parent)
        print(f'HF_HUB_OFFLINE=1, {rotulo}:')
        print('  ', (r.stdout + r.stderr).strip().split('\n')[-1])


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('info', 'download', 'cache', 'offline'))
    opt = cli.parse_args()
    {'info': info, 'download': download, 'cache': cache, 'offline': offline}[opt.modo]()


if __name__ == '__main__':
    main()
