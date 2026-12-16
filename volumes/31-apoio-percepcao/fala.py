"""Transcrição de fala com o Whisper: as amostras, o espectrograma, o texto e a taxa de erro de palavras.

Uso: python3 fala.py show  [--clip 1]                  (o arquivo WAV como números)
     python3 fala.py mel   [--clip 1]                  (o que o modelo recebe)
     python3 fala.py one   [--clip 1] [--model tiny]   (uma leitura: referência e transcrição)
     python3 fala.py run   [--model tiny]              (as oito leituras e a taxa de erro)
     python3 fala.py norm                              (a mesma transcrição, contada com e sem acentos)
     python3 fala.py lang                              (sem dizer o idioma ao modelo)
     python3 fala.py noise                             (ruído e outra voz por cima, em três níveis)
"""
import argparse

import comum

MODELOS = {'tiny': comum.FALA_PEQUENO, 'base': comum.FALA_MEDIO}


def carregar(qual):
    comum.preparar_torch()
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    p = comum.pasta(MODELOS[qual])
    return WhisperProcessor.from_pretrained(p), WhisperForConditionalGeneration.from_pretrained(p).eval()


def idioma_provavel(proc, modelo, x):
    """O primeiro passo do decodificador: a probabilidade de cada idioma. Devolve o mais provável e a chance."""
    import torch
    entrada = proc(x, sampling_rate=16000, return_tensors='pt').input_features
    inicio = torch.tensor([[modelo.generation_config.decoder_start_token_id]])
    with torch.no_grad():
        ultimo = modelo(input_features=entrada, decoder_input_ids=inicio).logits[0, -1]
    codigos = modelo.generation_config.lang_to_id
    ids = list(codigos.values())
    prob = ultimo[ids].softmax(-1)
    k = int(prob.argmax())
    return list(codigos)[k].strip('<|>'), float(prob[k])


def transcrever(proc, modelo, x, idioma='pt'):
    """O texto de uma gravação. idioma=None deixa o modelo escolher o idioma antes de transcrever."""
    import torch
    entrada = proc(x, sampling_rate=16000, return_tensors='pt').input_features
    with torch.no_grad():
        ids = modelo.generate(entrada, language=idioma, task='transcribe', num_beams=1, do_sample=False)
    return proc.batch_decode(ids, skip_special_tokens=True)[0].strip()


def taxa(proc, modelo, sinais=None, idioma='pt', acentos=True):
    """Erros e palavras das oito leituras. sinais troca os áudios, para o ruído."""
    E = N = 0
    linhas = []
    for k, (arq, ref) in enumerate(comum.leituras()):
        x = sinais[k] if sinais is not None else comum.ler_wav(arq)[0]
        hip = transcrever(proc, modelo, x, idioma)
        r, h = comum.palavras(ref, acentos), comum.palavras(hip, acentos)
        e = comum.erros(r, h)
        E, N = E + e, N + len(r)
        linhas.append((arq, e, len(r), hip))
    return E, N, linhas


def show(clip):
    arq = comum.leituras()[clip - 1][0]
    x, sr = comum.ler_wav(arq)
    print(f'{arq}: {sr} amostras por segundo, {len(x)} amostras, {len(x) / sr:.2f} s, mono, 16 bits')
    meio = len(x) // 2
    print('amostras do meio: ' + ' '.join(f'{v:+.4f}' for v in x[meio:meio + 6]))
    print(f'maior valor absoluto: {abs(x).max():.4f}; um bloco de 25 ms tem {sr * 25 // 1000} amostras')


def mel(clip):
    comum.preparar_torch()
    from transformers import WhisperFeatureExtractor
    fe = WhisperFeatureExtractor.from_pretrained(comum.pasta(comum.FALA_PEQUENO))
    arq = comum.leituras()[clip - 1][0]
    x, sr = comum.ler_wav(arq)
    f = fe(x, sampling_rate=sr, return_tensors='np').input_features[0]
    quadros = len(x) // fe.hop_length
    print(f'janela: {fe.n_samples // sr} s; um quadro a cada {fe.hop_length} amostras ({1000 * fe.hop_length // sr} ms)')
    print(f'espectrograma: {f.shape[0]} faixas de frequência x {f.shape[1]} quadros')
    print(f'{arq}: {len(x) / sr:.2f} s ocupam {quadros} quadros; os outros {f.shape[1] - quadros} são silêncio de enchimento')
    print(f'valores de {f.min():.2f} a {f.max():.2f}, em escala logarítmica')


def one(clip, qual):
    proc, modelo = carregar(qual)
    arq, ref = comum.leituras()[clip - 1]
    hip = transcrever(proc, modelo, comum.ler_wav(arq)[0])
    r, h = comum.palavras(ref), comum.palavras(hip)
    import textwrap
    for rotulo, texto in [('referência:  ', ref), ('transcrição: ', hip)]:
        print(textwrap.fill(texto, 78, initial_indent=rotulo, subsequent_indent=' ' * 13))
    print(f'erros {comum.erros(r, h)} em {len(r)} palavras da referência')


def run(qual):
    import time
    proc, modelo = carregar(qual)
    t = time.time()
    E, N, linhas = taxa(proc, modelo)
    print(f'whisper-{qual}, idioma dado: pt')
    for arq, e, n, hip in linhas:
        print(f'{arq:13s} {e:2d} erros em {n:2d} palavras | {hip[:38]}...')
    print(f'taxa de erro de palavras: {E} / {N} = {E / N:.3f}')
    print(f'tempo nas oito leituras: {time.time() - t:.1f} s')


def norm():
    proc, modelo = carregar('tiny')
    E1, N, _ = taxa(proc, modelo)
    E2, _, _ = taxa(proc, modelo, acentos=False)
    print(f'com acentos: {E1} / {N} = {E1 / N:.3f}')
    print(f'sem acentos: {E2} / {N} = {E2 / N:.3f}')
    print(f'erros que eram só de acento: {E1 - E2}')


def lang():
    proc, modelo = carregar('tiny')
    print('leitura       | inteira    | 2 s        | 1 s        | 0,5 s')
    for arq, _ in comum.leituras():
        x, sr = comum.ler_wav(arq)
        celulas = []
        for corte in [len(x), 2 * sr, sr, sr // 2]:
            lg, p = idioma_provavel(proc, modelo, x[:corte])
            celulas.append(f'{lg} {p:.3f}'.ljust(10))
        print(f'{arq:13s} | ' + ' | '.join(celulas).rstrip())
    E, N, _ = taxa(proc, modelo, idioma=None)
    print(f'taxa de erro sem dizer o idioma: {E} / {N} = {E / N:.3f}')


def noise():
    import numpy as np
    proc, modelo = carregar('tiny')
    limpos = [comum.ler_wav(a)[0] for a, _ in comum.leituras()]
    rng = np.random.default_rng(67)
    branco = [rng.standard_normal(len(x)).astype(np.float32) for x in limpos]
    voz = [np.resize(limpos[(k + 4) % 8], len(x)) for k, x in enumerate(limpos)]   # outra leitura, da mesma voz

    def misturar(x, r, snr):
        potencia = float((x ** 2).mean()) / float((r ** 2).mean()) / 10 ** (snr / 10)
        return x + r * potencia ** 0.5

    E, N, _ = taxa(proc, modelo)
    print('mistura               | SNR dB | erros | taxa')
    print(f'sem ruído             |      - | {E:5d} | {E / N:.3f}')
    for rotulo, ruidos in [('ruído branco', branco), ('outra leitura', voz)]:
        for snr in [20, 10, 0]:
            E, N, _ = taxa(proc, modelo, [misturar(x, r, snr) for x, r in zip(limpos, ruidos)])
            print(f'{rotulo:21s} | {snr:6d} | {E:5d} | {E / N:.3f}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['show', 'mel', 'one', 'run', 'norm', 'lang', 'noise'])
    ap.add_argument('--clip', type=int, default=1, choices=range(1, 9))
    ap.add_argument('--model', default='tiny', choices=['tiny', 'base'])
    a = ap.parse_args()
    if a.operacao == 'show':
        show(a.clip)
    elif a.operacao == 'mel':
        mel(a.clip)
    elif a.operacao == 'one':
        one(a.clip, a.model)
    elif a.operacao == 'run':
        run(a.model)
    elif a.operacao == 'norm':
        norm()
    elif a.operacao == 'lang':
        lang()
    else:
        noise()


if __name__ == '__main__':
    main()
