"""Na feira: o que o modelo decide sozinho e o que vai para uma pessoa, nas fotos e nas leituras.

Uso: python3 feira.py photos   (livros acima de 0,7 aceitos; de 0,3 a 0,7, para revisão)
     python3 feira.py speech   (transcrições com confiança média baixa, para revisão)
"""
import argparse

import comum

ACEITA, REVISA = 0.7, 0.3
CORTE_FALA = -0.45          # média do log da probabilidade dos tokens, escolhida olhando estas oito leituras


def photos():
    import detectar
    proc, modelo = detectar.carregar()
    print('foto          | aceitos: acerto falsa ignorada | revisão: acerto falsa ignorada')
    soma = {k: 0 for k in ['a_ac', 'a_fa', 'a_ig', 'r_ac', 'r_fa', 'r_ig']}
    for a in comum.anotacoes():
        img, _ = comum.foto(a['arquivo'][:-4])
        res, _, _ = detectar.casar(detectar.detectar(proc, modelo, img, REVISA), a)
        conta = {}
        for s, _, tipo, _ in res:
            k = ('a_' if s >= ACEITA else 'r_') + {'acerto': 'ac', 'falsa': 'fa', 'ignorada': 'ig'}[tipo]
            conta[k] = conta.get(k, 0) + 1
        for k in soma:
            soma[k] += conta.get(k, 0)
        c = [conta.get(k, 0) for k in soma]
        print(f'{a["arquivo"][:-4]:13s} | {c[0]:16d} {c[1]:5d} {c[2]:8d} | {c[3]:15d} {c[4]:5d} {c[5]:8d}')
    c = list(soma.values())
    print(f'{"todas":13s} | {c[0]:16d} {c[1]:5d} {c[2]:8d} | {c[3]:15d} {c[4]:5d} {c[5]:8d}')
    print(f'caixas para uma pessoa olhar: {sum(c[3:])}; aceitas sem olhar: {sum(c[:3])}')


def speech():
    import torch
    import fala
    proc, modelo = fala.carregar('tiny')
    print('leitura       | erros | palavras | média log-prob | tokens abaixo de 0,5 | decisão')
    rev = ace = 0
    for arq, ref in comum.leituras():
        x, _ = comum.ler_wav(arq)
        entrada = proc(x, sampling_rate=16000, return_tensors='pt').input_features
        with torch.no_grad():
            o = modelo.generate(entrada, language='pt', task='transcribe', num_beams=1, do_sample=False,
                                return_dict_in_generate=True, output_scores=True)
        lp = modelo.compute_transition_scores(o.sequences, o.scores, normalize_logits=True)[0]
        hip = proc.batch_decode(o.sequences, skip_special_tokens=True)[0]
        r = comum.palavras(ref)
        e = comum.erros(r, comum.palavras(hip))
        media = float(lp.mean())
        decisao = 'revisar' if media < CORTE_FALA else 'aceitar'
        if decisao == 'revisar':
            rev += e
        else:
            ace += e
        print(f'{arq:13s} | {e:5d} | {len(r):8d} | {media:14.3f} | {int((lp.exp() < 0.5).sum()):20d} | {decisao}')
    print(f'erros nas leituras para revisar: {rev}; nas aceitas: {ace}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('operacao', choices=['photos', 'speech'])
    a = ap.parse_args()
    photos() if a.operacao == 'photos' else speech()


if __name__ == '__main__':
    main()
