"""A câmera e o microfone do Mac: uma foto e uma fala suas, nos mesmos modelos do volume.

Uso: python3 meu_mac.py devices                     (câmeras e microfones que o ffmpeg vê)
     python3 meu_mac.py photo [--threshold 0.5]     (tira uma foto e procura objetos)
     python3 meu_mac.py voice [--seconds 5]         (grava a sua voz e transcreve)
     python3 meu_mac.py image ARQUIVO [--threshold 0.5]
     python3 meu_mac.py audio ARQUIVO.wav
devices, photo e voice pedem um Mac, o ffmpeg (brew install ffmpeg) e a permissão do
Terminal para a câmera e o microfone: Ajustes do Sistema > Privacidade e Segurança.
Nada sai do Mac: a foto e o som ficam na pasta saida, e os modelos rodam aqui.
"""
import argparse
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import comum

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI / 'saida'


def ffmpeg(*args):
    if sys.platform != 'darwin' or not shutil.which('ffmpeg'):
        sys.exit('pede um Mac com o ffmpeg: brew install ffmpeg')
    return subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', *args],
                          capture_output=True, text=True)


def dispositivos():
    r = ffmpeg('-loglevel', 'info', '-f', 'avfoundation', '-list_devices', 'true', '-i', '')
    for linha in r.stderr.splitlines():
        if 'AVFoundation' in linha:
            print(linha.split('] ', 1)[-1])


def imagem(arquivo, limiar):
    from PIL import Image
    import detectar
    proc, modelo = detectar.carregar()
    img = Image.open(arquivo).convert('RGB')
    caixas = detectar.detectar(proc, modelo, img, limiar)
    print(f'{Path(arquivo).name}: {img.width} × {img.height} pixels, '
          f'{len(caixas)} caixas com confiança de {limiar} ou mais')
    for s, rotulo, b in caixas[:12]:
        print(f'{s:.3f}  {rotulo:12s} x {b[0]:5.0f}  y {b[1]:5.0f}  '
              f'largura {b[2]:5.0f}  altura {b[3]:5.0f}')
    print('por rótulo: ' + ', '.join(f'{r} {n}' for r, n in
                                      Counter(c[1] for c in caixas).most_common()))


def audio(arquivo):
    import fala
    x, taxa = comum.ler_wav(Path(arquivo).resolve())
    if taxa != 16000:
        sys.exit(f'{taxa} amostras por segundo; o Whisper pede 16000')
    proc, modelo = fala.carregar('tiny')
    print(f'{Path(arquivo).name}: {len(x) / taxa:.1f} s')
    import textwrap
    print(textwrap.fill(fala.transcrever(proc, modelo, x), 78,
                        initial_indent='transcrição: ', subsequent_indent=' ' * 13))


def foto(limiar):
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / 'camera.jpg'
    r = ffmpeg('-f', 'avfoundation', '-framerate', '30', '-i', '0',
               '-frames:v', '1', '-y', str(destino))
    if r.returncode:
        sys.exit('a câmera não respondeu; confira a permissão do Terminal\n' + r.stderr)
    imagem(destino, limiar)


def voz(segundos):
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / 'voz.wav'
    print(f'gravando {segundos} s: fale agora')
    r = ffmpeg('-f', 'avfoundation', '-i', ':0', '-t', str(segundos), '-ar', '16000',
               '-ac', '1', '-sample_fmt', 's16', '-y', str(destino))
    if r.returncode:
        sys.exit('o microfone não respondeu; confira a permissão do Terminal\n' + r.stderr)
    audio(destino)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    ap.add_argument('acao', choices=('devices', 'photo', 'voice', 'image', 'audio'))
    ap.add_argument('arquivo', nargs='?')
    ap.add_argument('--threshold', type=float, default=0.5)
    ap.add_argument('--seconds', type=int, default=5)
    a = ap.parse_args()
    if a.acao in ('image', 'audio') and not a.arquivo:
        ap.error(f'{a.acao} pede o caminho de um arquivo')
    if a.acao == 'devices':
        dispositivos()
    elif a.acao == 'photo':
        foto(a.threshold)
    elif a.acao == 'voice':
        voz(a.seconds)
    elif a.acao == 'image':
        imagem(a.arquivo, a.threshold)
    else:
        audio(a.arquivo)


if __name__ == '__main__':
    main()
