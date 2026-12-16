"""A esteira de integração contínua do serviço: cada mudança passa por ela antes de ir ao ar.

Uso: python3 ci.py                    (a esteira, nesta pasta)
     python3 ci.py --change corte     (a mesma esteira numa cópia com uma mudança proposta)
A esteira para no primeiro passo que falha. Um serviço de CI, como o GitHub Actions,
roda os mesmos passos a cada envio ao repositório: veja o arquivo .github/workflows/ci.yml.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PASSOS = [('requisitos fixados', None),
          ('testes do serviço', ['testar.py', 'servico']),
          ('testes do modelo', ['testar.py', 'modelo']),
          ('testes do pacote', ['testar.py', 'pacote']),
          ('pacote montado', ['empacotar.py', 'build'])]
MUDANCAS = {'corte': ('embed.py', 'LIMITE = 128 ', 'LIMITE = 8   ',
                      'corta cada mensagem em 8 tokens, para responder mais rápido')}


def requisitos_fixados(pasta):
    linhas = [l.split('#')[0].strip() for l in (pasta / 'requisitos.txt').read_text().splitlines()]
    soltas = [l for l in linhas if l and '==' not in l]
    return not soltas, f'{len([l for l in linhas if l])} bibliotecas com versão exata'


def esteira(pasta):
    for n, (nome, cmd) in enumerate(PASSOS, 1):
        if cmd is None:
            ok, detalhe = requisitos_fixados(pasta)
            saida = []
        else:
            r = subprocess.run([sys.executable, *cmd], cwd=pasta, capture_output=True, text=True)
            ok, saida = r.returncode == 0, r.stdout.strip().splitlines()
            detalhe = saida[-1] if saida and cmd[0] == 'testar.py' else ''
            if cmd[0] == 'empacotar.py':
                detalhe = next((l[:19] + '…' for l in saida if l.startswith('sha256')), '')
        print(f"passo {n} | {nome:18s} | {'ok' if ok else 'FALHOU':6s} | {detalhe}")
        if not ok:
            for linha in saida:
                if linha.startswith('FALHOU') or linha.startswith('        '):
                    print('   ' + linha.strip())
            print(f'esteira parada no passo {n}: a mudança não vai para produção')
            return False
    print('esteira completa: o pacote pode ser implantado')
    return True


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('--change', choices=sorted(MUDANCAS))
    opt = cli.parse_args()
    pasta = AQUI
    if opt.change:
        arquivo, antes, depois, motivo = MUDANCAS[opt.change]
        pasta = Path(tempfile.mkdtemp()) / 'copia'
        shutil.copytree(AQUI, pasta, ignore=shutil.ignore_patterns('__pycache__', 'dist'))
        texto = (pasta / arquivo).read_text(encoding='utf-8')
        (pasta / arquivo).write_text(texto.replace(antes, depois, 1), encoding='utf-8')
        print(f'mudança proposta em {arquivo}: {motivo}')
    sys.exit(0 if esteira(pasta) else 1)


if __name__ == '__main__':
    main()
