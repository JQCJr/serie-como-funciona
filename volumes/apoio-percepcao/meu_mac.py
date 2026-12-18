"""A câmera e o microfone do Mac: uma foto e uma fala suas, nos mesmos modelos do volume.

Uso: python3 meu_mac.py devices                     (câmeras e microfones que o Mac vê)
     python3 meu_mac.py photo [--threshold 0.5] [--device N]  (tira uma foto e procura objetos)
     python3 meu_mac.py voice [--seconds 5] [--device N]      (grava a sua voz e transcreve)
     python3 meu_mac.py image ARQUIVO [--threshold 0.5]
     python3 meu_mac.py audio ARQUIVO.wav
devices, photo e voice pedem um Mac e a permissão do Terminal para a câmera e o
microfone: Ajustes do Sistema > Privacidade e Segurança. Com o ffmpeg (brew install
ffmpeg), usam o ffmpeg; sem o Homebrew, usam o OpenCV e o sounddevice:
python3 -m pip install opencv-python sounddevice
--device escolhe a câmera ou o microfone pelo número que devices mostra; sem ele, a
câmera 0 e o microfone padrão. Nada sai do Mac: a foto fica em saida/camera.jpg e o
som em saida/voz.wav, sobrescritos a cada vez; os modelos rodam aqui.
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


SEM_NADA = ('pede o ffmpeg (brew install ffmpeg) ou, sem o Homebrew:\n'
            'python3 -m pip install opencv-python sounddevice')


def tem_ffmpeg():
    if sys.platform != 'darwin':
        sys.exit('pede um Mac: a câmera e o microfone são lidos pelo AVFoundation')
    return shutil.which('ffmpeg') is not None


def ffmpeg(*args):
    return subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', *args],
                          capture_output=True, text=True)


def biblioteca(nome):
    """O OpenCV ou o sounddevice, para quem não tem o ffmpeg."""
    try:
        return __import__(nome)
    except ImportError:
        sys.exit(SEM_NADA)


def dispositivos():
    if tem_ffmpeg():
        r = ffmpeg('-loglevel', 'info', '-f', 'avfoundation', '-list_devices', 'true', '-i', '')
        for linha in r.stderr.splitlines():
            if 'AVFoundation' in linha:
                print(linha.split('] ', 1)[-1])
        return
    cv2, sd = biblioteca('cv2'), biblioteca('sounddevice')
    print('pelo OpenCV e pelo sounddevice, sem o ffmpeg')
    for i in range(4):
        cam = cv2.VideoCapture(i, cv2.CAP_AVFOUNDATION)
        if cam.isOpened():
            print(f'câmera [{i}]: {int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))} × '
                  f'{int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))} pixels')
        cam.release()
    for i, d in enumerate(sd.query_devices()):
        if d['max_input_channels'] > 0:
            print(f'microfone [{i}]: {d["name"]}')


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


def foto(limiar, n=None):
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / 'camera.jpg'
    print(f'câmera {n or 0} · grava em saida/camera.jpg')
    if tem_ffmpeg():
        r = ffmpeg('-f', 'avfoundation', '-framerate', '30', '-i', str(n or 0),
                   '-frames:v', '1', '-y', str(destino))
        if r.returncode:
            sys.exit('a câmera não respondeu; confira a permissão do Terminal\n' + r.stderr)
    else:
        cv2 = biblioteca('cv2')
        cam = cv2.VideoCapture(n or 0, cv2.CAP_AVFOUNDATION)
        ok, quadro = False, None
        for _ in range(30):  # os primeiros quadros saem escuros, antes da exposição
            ok, quadro = cam.read()
        cam.release()
        if not ok:
            sys.exit('a câmera não respondeu; confira a permissão do Terminal')
        cv2.imwrite(str(destino), quadro)
    imagem(destino, limiar)


def voz(segundos, n=None):
    SAIDA.mkdir(exist_ok=True)
    destino = SAIDA / 'voz.wav'
    qual = 'padrão' if n is None else n
    print(f'microfone {qual} · grava em saida/voz.wav')
    if tem_ffmpeg():
        print(f'gravando {segundos} s: fale agora')
        r = ffmpeg('-f', 'avfoundation', '-i', f':{n or 0}', '-t', str(segundos), '-ar', '16000',
                   '-ac', '1', '-sample_fmt', 's16', '-y', str(destino))
        if r.returncode:
            sys.exit('o microfone não respondeu; confira a permissão do Terminal\n' + r.stderr)
    else:
        import wave
        sd = biblioteca('sounddevice')
        print(f'gravando {segundos} s: fale agora')
        x = sd.rec(segundos * 16000, samplerate=16000, channels=1, dtype='int16',
                   device=n)
        sd.wait()
        with wave.open(str(destino), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(x.tobytes())
    audio(destino)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    ap.add_argument('acao', choices=('devices', 'photo', 'voice', 'image', 'audio'))
    ap.add_argument('arquivo', nargs='?')
    ap.add_argument('--threshold', type=float, default=0.5)
    ap.add_argument('--seconds', type=int, default=5)
    ap.add_argument('--device', type=int, help='número da câmera ou do microfone, de devices')
    a = ap.parse_args()
    if a.acao in ('image', 'audio') and not a.arquivo:
        ap.error(f'{a.acao} pede o caminho de um arquivo')
    if a.acao == 'devices':
        dispositivos()
    elif a.acao == 'photo':
        foto(a.threshold, a.device)
    elif a.acao == 'voice':
        voz(a.seconds, a.device)
    elif a.acao == 'image':
        imagem(a.arquivo, a.threshold)
    else:
        audio(a.arquivo)


if __name__ == '__main__':
    main()
