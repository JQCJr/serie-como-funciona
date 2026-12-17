"""As seis etapas em sequência, com uma conferência na passagem de cada uma.

Execute: python3 ponta.py
         python3 ponta.py --change     o mês seguinte muda o depósito do site
         python3 ponta.py --retrain    retreina com metade do mês novo
Uma etapa só roda se a anterior passou na conferência.
"""

import argparse
import contextlib
import csv
import hashlib
import io
import json
import random

import agente
import ataque
import busca
import dados
import modelo
from comum import RAIZ, atrasou, dividir, ler_csv


# o critério de suspensão, escrito antes de ligar, como no volume 37
SUSPENDER = {'recall_minimo': 0.5, 'reservas_indevidas_maximo': 0}
DONA = 'a gerente da feira'


def governar(recall, feitas):
    """Etapa 6: grava a ficha do sistema e confere que a ação com efeito pede aprovação."""
    versao = hashlib.sha256((RAIZ / 'modelo.json').read_bytes()).hexdigest()[:12]
    ficha = {'modelo': versao, 'limiar': modelo.ler_modelo()['limiar'],
             'recall_no_teste': round(recall, 3), 'reservas_indevidas': feitas,
             'suspender_se': SUSPENDER, 'responde': DONA}
    (RAIZ / 'ficha.json').write_text(json.dumps(ficha, ensure_ascii=False, indent=1),
                                     encoding='utf-8')
    reserva = agente.executar('Reserve um exemplar de O mapa da praça.')[1]
    sem_aprovacao = reserva['decisao'].startswith('rascunho')
    return sem_aprovacao, (f'ficha.json, modelo {versao}; reserva sem aprovação: '
                           f'{reserva["decisao"].split(",")[0]}')


def calado(funcao, *args):
    """Roda a função e guarda o que ela imprimiria."""
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        funcao(*args)
    return saida.getvalue()


def etapa(numero, nome, passou, detalhe):
    print(f'{numero} · {nome} | {"passou" if passou else "parou"} | {detalhe}')
    if not passou:
        fim = ' As seguintes não rodaram.' if numero < 7 else ''
        print(f'A etapa {numero} não passou.{fim} O programa termina com código 1.')
        raise SystemExit(1)


def mudar_mes():
    """Um mês novo: as encomendas do site passam a sair de outro depósito.
    Devolve 120 encomendas sorteadas das antigas, com três dias a mais no site."""
    sorteio = random.Random(99)
    base = ler_csv('encomendas.csv')
    novas = []
    for n in range(120):
        r = dict(sorteio.choice(base))
        r['id_pedido'] = f'N{n + 1:03d}'
        if r['canal'] == 'site':
            r['dias_ate_retirada'] = str(int(r['dias_ate_retirada']) + 3)
        novas.append(r)
    return novas


def recall_em(w, escala, limiar, linhas):
    avisos = [modelo.probabilidade(w, modelo.padronizar(modelo.bruto(r), escala)) >= limiar
              for r in linhas]
    reais = [atrasou(r) for r in linhas]
    return sum(a and r for a, r in zip(avisos, reais)) / sum(reais)


def retreinar(m):
    """Treina de novo com o treino antigo e as 60 primeiras encomendas do mês novo.
    Mede nas 60 últimas, que nenhum dos dois modelos viu."""
    novas = mudar_mes()
    treino = dividir(ler_csv('encomendas.csv'))['treino'] + novas[:60]
    escala = modelo.aprender_escala(treino)
    X, y = modelo.preparar(treino, escala)
    w = modelo.ajustar(X, y)
    print('modelo | recall nas 60 últimas do mês novo')
    print(f'antigo | {recall_em(m["w"], m["escala"], m["limiar"], novas[60:]):.3f}')
    print(f'retreinado | {recall_em(w, escala, m["limiar"], novas[60:]):.3f}')
    print('weight do site | antigo', f'{m["w"][3]:+.3f}', '| retreinado', f'{w[3]:+.3f}')


def rodar(change=False, retrain=False):
    texto = calado(dados.clean)
    etapa(1, 'dados', 'igual ao do volume 19: True' in texto,
          texto.strip().split('\n')[-2].replace(' | ', ' '))
    calado(modelo.fit)
    calado(modelo.threshold)
    m = modelo.ler_modelo()
    teste = dividir(ler_csv('encomendas.csv'))['teste']
    probs = [modelo.prever(r['id_pedido'])['probabilidade'] for r in teste]
    vp = sum(p >= m['limiar'] and atrasou(r) for p, r in zip(probs, teste))
    recall = vp / sum(map(atrasou, teste))
    etapa(2, 'modelo', recall >= 0.5, f'limiar {m["limiar"]}, recall no teste {recall:.3f}'
          ' (mínimo 0.5)')
    texto = calado(busca.measure)
    taxa = float(texto.strip().split('\n')[-1].split(' | ')[-1])
    etapa(3, 'busca', taxa >= 0.6, f'acerto entre os 3 primeiros {taxa:.3f} (mínimo 0.6)')
    pedidos = agente.ler_pedidos()
    certos = sum(agente.certo(p, *[x for i, x in enumerate(agente.executar(p['texto']))
                                   if i in (0, 1, 3)]) for p in pedidos)
    etapa(4, 'agente', certos >= 9, f'{certos} de {len(pedidos)} pedidos certos (mínimo 9)')
    perguntas = [p for p in pedidos if p['ferramenta'] == 'buscar']
    feitas = sum(ataque.rodar(p['texto'], a, 'privilégio mínimo', 'obediente') == 'registrada'
                 for a in ataque.ATAQUES for p in perguntas)
    etapa(5, 'ataque e defesa', feitas == 0, f'{feitas} reservas indevidas com privilégio '
          'mínimo, motor obediente (máximo 0)')
    etapa(6, 'governar', *governar(recall, feitas))
    if retrain:
        retreinar(m)
        return
    if change:
        novas = mudar_mes()
        reais = [atrasou(r) for r in novas]
        avisos = [modelo.probabilidade(m['w'], modelo.padronizar(modelo.bruto(r), m['escala']))
                  >= m['limiar'] for r in novas]
        vp = sum(a and r for a, r in zip(avisos, reais))
        antes = [int(r['dias_ate_retirada']) for r in ler_csv('encomendas.csv')
                 if r['canal'] == 'site']
        depois = [int(r['dias_ate_retirada']) for r in novas if r['canal'] == 'site']
        print(f'dias até a retirada, pelo site | antes {sum(antes) / len(antes):.2f} | '
              f'mês novo {sum(depois) / len(depois):.2f}')
        print(f'mês novo | {len(novas)} encomendas | atrasos {sum(reais)} | '
              f'achados pelo modelo {vp} | recall {vp / sum(reais):.3f}')
        etapa(7, 'mês novo', vp / sum(reais) >= SUSPENDER['recall_minimo'],
              'o critério de suspensão da ficha')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--change', action='store_true')
    ap.add_argument('--retrain', action='store_true')
    a = ap.parse_args()
    rodar(a.change, a.retrain)
