"""O pacote do serviço: os mesmos arquivos dão sempre o mesmo pacote, byte a byte.

Uso: python3 empacotar.py build     (grava dist/servico-feira.zip)
     python3 empacotar.py check     (duas montagens iguais; e o que estraga isso)
O modelo base, o MiniLM, não entra no pacote: vem do Hub pelo commit fixado em comum.py.
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DIST = AQUI / 'dist'
CODIGO = ['acervo.py', 'comum.py', 'embed.py', 'modelo.py', 'servir.py', 'requisitos.txt']
MODELO = ['ficha.json', 'cabeca.safetensors']
DATA = (2026, 12, 1, 0, 0, 0)          # a mesma data em todas as entradas


def montar(destino, data=DATA, ordem=sorted, modelo=AQUI / 'modelo-feira'):
    """Um zip com os arquivos em ordem fixa, data fixa e permissões fixas."""
    arquivos = {nome: AQUI / nome for nome in CODIGO}
    arquivos.update({f'modelo-feira/{nome}': Path(modelo) / nome for nome in MODELO})
    with zipfile.ZipFile(destino, 'w') as z:
        for nome in ordem(arquivos):
            info = zipfile.ZipInfo(f'servico-feira/{nome}', data)
            info.compress_type = zipfile.ZIP_STORED   # sem compressão: outra versão
                                                      # do zlib daria outros bytes
            info.external_attr = 0o644 << 16
            z.writestr(info, arquivos[nome].read_bytes())
    return hashlib.sha256(Path(destino).read_bytes()).hexdigest()


def build():
    DIST.mkdir(exist_ok=True)
    destino = DIST / 'servico-feira.zip'
    resumo = montar(destino)
    ficha = json.loads((AQUI / 'modelo-feira' / 'ficha.json').read_text(encoding='utf-8'))
    (DIST / 'servico-feira.sha256').write_text(f'{resumo}  servico-feira.zip\n', encoding='utf-8')
    with zipfile.ZipFile(destino) as z:
        nomes = z.namelist()
    print(f"servico-feira.zip | {len(nomes)} arquivos | modelo versão {ficha['versao']}")
    print(f'sha256 {resumo}')
    for nome in nomes:
        print(f'   {nome}')


def check():
    DIST.mkdir(exist_ok=True)
    a = montar(DIST / 'a.zip')
    b = montar(DIST / 'b.zip')
    print('duas montagens seguidas, mesmo resumo:', a == b)
    c = montar(DIST / 'c.zip', data=(2026, 12, 1, 1, 0, 0))
    print('a mesma montagem uma hora depois, com a hora no zip, mesmo resumo:', a == c)
    d = montar(DIST / 'd.zip', ordem=lambda xs: sorted(xs, reverse=True))
    print('os mesmos arquivos em outra ordem, mesmo resumo:', a == d)
    for nome in 'abcd':
        (DIST / f'{nome}.zip').unlink()


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('build', 'check'))
    opt = cli.parse_args()
    build() if opt.modo == 'build' else check()


if __name__ == '__main__':
    main()
