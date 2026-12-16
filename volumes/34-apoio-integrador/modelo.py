"""Etapa 2 · Modelo: a probabilidade de uma retirada atrasar.

Execute: python3 modelo.py fit
"""

import argparse
import json

from comum import (NOMES, RAIZ, ajustar, aprender_escala, atrasou, bruto, contar,
                   dividir, ler_csv, ler_modelo, padronizar, perda, probabilidade)

LIMIARES = (0.2, 0.3, 0.4, 0.5, 0.6)


def preparar(linhas, escala):
    return [padronizar(bruto(r), escala) for r in linhas], [atrasou(r) for r in linhas]


def fit():
    p = dividir(ler_csv('encomendas.csv'))
    escala = aprender_escala(p['treino'])
    X, y = preparar(p['treino'], escala)
    w = ajustar(X, y)
    Xv, yv = preparar(p['validacao'], escala)
    print(f'loss no treino | {perda(w, X, y):.4f} | na validação | {perda(w, Xv, yv):.4f}')
    pares = [f'{n} {v:+.3f}' for n, v in zip(['bias'] + NOMES, w)]
    print('weights |', ' | '.join(pares[:4]))
    print('weights |', ' | '.join(pares[4:]))
    modelo = {'w': w, 'escala': escala, 'limiar': None}
    (RAIZ / 'modelo.json').write_text(json.dumps(modelo), encoding='utf-8')
    print('gravado | modelo.json, ainda sem limiar')


def medidas(vp, fp, fn):
    precisao = vp / (vp + fp) if vp + fp else 0.0
    recall = vp / (vp + fn) if vp + fn else 0.0
    return precisao, recall


def threshold(recall_minimo=0.8):
    m = ler_modelo()
    p = dividir(ler_csv('encomendas.csv'))
    Xv, yv = preparar(p['validacao'], m['escala'])
    probs = [probabilidade(m['w'], x) for x in Xv]
    print('limiar | avisos | VP | FP | FN | precisão | recall')
    escolhido = None
    for limiar in LIMIARES:
        vp, fp, fn, _vn = contar(probs, yv, limiar)
        prec, rec = medidas(vp, fp, fn)
        print(f'{limiar} | {vp + fp} | {vp} | {fp} | {fn} | {prec:.3f} | {rec:.3f}')
        if rec >= recall_minimo:
            escolhido = limiar          # o maior limiar que ainda acha 80% dos atrasos
    m['limiar'] = escolhido
    (RAIZ / 'modelo.json').write_text(json.dumps(m), encoding='utf-8')
    print(f'escolhido | {escolhido} | o maior com recall de pelo menos {recall_minimo}')


def test():
    m = ler_modelo()
    if m['limiar'] is None:
        raise SystemExit('Falta o limiar. Rode antes: python3 modelo.py threshold')
    p = dividir(ler_csv('encomendas.csv'))
    Xt, yt = preparar(p['teste'], m['escala'])
    probs = [probabilidade(m['w'], x) for x in Xt]
    vp, fp, fn, vn = contar(probs, yt, m['limiar'])
    prec, rec = medidas(vp, fp, fn)
    print(f'teste, limiar {m["limiar"]} | VP {vp} | FP {fp} | FN {fn} | VN {vn}')
    print(f'precisão | {prec:.3f} | recall | {rec:.3f} | avisos | {vp + fp} de {len(yt)}')


def prever(id_pedido):
    """A ferramenta que o agente chama: probabilidade e aviso de uma encomenda."""
    m = ler_modelo()
    linha = next((r for r in ler_csv('encomendas.csv') if r['id_pedido'] == id_pedido), None)
    if linha is None:
        return {'erro': f'encomenda {id_pedido} não encontrada'}
    prob = probabilidade(m['w'], padronizar(bruto(linha), m['escala']))
    return {'pedido': id_pedido, 'probabilidade': round(prob, 3),
            'aviso': prob >= m['limiar'], 'limiar': m['limiar']}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('mode', choices=['fit', 'threshold', 'test', 'predict'])
    ap.add_argument('pedido', nargs='?', default='E001')
    a = ap.parse_args()
    if a.mode == 'predict':
        print(json.dumps(prever(a.pedido), ensure_ascii=False))
    else:
        {'fit': fit, 'threshold': threshold, 'test': test}[a.mode]()
