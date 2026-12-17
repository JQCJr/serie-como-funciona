"""Segundo caso: encomendas sem ordem no tempo.

Execute: python3 encomendas.py inspect
"""

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path
from statistics import mean, median, pstdev

RAIZ = Path(__file__).resolve().parent
ALVO = 'dias_ate_retirada'
NUMERICAS = ('paginas', 'preco_centavos')
FAIXA = {'paginas': (16, 2000), 'preco_centavos': (500, 50000)}
SEMENTE = 2026


def ler():
    with (RAIZ / 'dados2' / 'encomendas.csv').open(
        encoding='utf-8', newline=''
    ) as f:
        return list(csv.DictReader(f))


def numero(linha, coluna):
    """Devolve o inteiro da célula, ou None se estiver vazia ou fora da faixa."""
    texto = linha[coluna].strip()
    if not texto:
        return None
    valor = int(texto)
    minimo, maximo = FAIXA[coluna]
    return valor if minimo <= valor <= maximo else None


def dividir_linhas(linhas, semente=SEMENTE):
    """Sorteia as linhas: 60% para treino, 20% para validação e 20% para teste."""
    ordem = linhas[:]
    random.Random(semente).shuffle(ordem)
    a, b = len(ordem) * 6 // 10, len(ordem) * 8 // 10
    return {'treino': ordem[:a], 'validacao': ordem[a:b], 'teste': ordem[b:]}


def dividir_clientes(linhas, semente=SEMENTE):
    """Sorteia os clientes: as encomendas de um cliente ficam do mesmo lado."""
    clientes = sorted({r['id_cliente'] for r in linhas})
    random.Random(semente).shuffle(clientes)
    a, b = len(clientes) * 6 // 10, len(clientes) * 8 // 10
    lado = {c: 'treino' for c in clientes[:a]}
    lado.update({c: 'validacao' for c in clientes[a:b]})
    lado.update({c: 'teste' for c in clientes[b:]})
    partes = {'treino': [], 'validacao': [], 'teste': []}
    for r in linhas:
        partes[lado[r['id_cliente']]].append(r)
    return partes


def aprender(treino):
    """Calcula, só com o treino, tudo o que a transformação precisa guardar."""
    regras = {'generos': [], 'numericas': {}}
    contagem = Counter(r['genero'] for r in treino)
    regras['generos'] = sorted(g for g, n in contagem.items() if n >= 3)
    for coluna in NUMERICAS:
        validos = [v for v in (numero(r, coluna) for r in treino) if v is not None]
        regras['numericas'][coluna] = {
            'mediana': float(median(validos)),
            'media': round(mean(validos), 4),
            'desvio': round(pstdev(validos), 4),
        }
    return regras


def transformar(linha, regras):
    """Aplica as regras aprendidas a uma linha de qualquer partição."""
    saida = {'id_pedido': linha['id_pedido']}
    for coluna in NUMERICAS:
        r = regras['numericas'][coluna]
        valor = numero(linha, coluna)
        saida[coluna + '_ausente'] = int(valor is None)
        if valor is None:
            valor = r['mediana']
        saida[coluna + '_z'] = round((valor - r['media']) / r['desvio'], 4)
    saida['canal_site'] = int(linha['canal'] == 'site')
    for genero in regras['generos']:
        saida['genero_' + genero] = int(linha['genero'] == genero)
    saida['genero_outro'] = int(linha['genero'] not in regras['generos'])
    if linha[ALVO] != '':                  # pedido ainda sem retirada: sem alvo
        saida[ALVO] = int(linha[ALVO])
    return saida


def mae(prever, linhas):
    return mean(abs(prever(r) - int(r[ALVO])) for r in linhas)


def regras_de_previsao(treino):
    geral = mean(int(r[ALVO]) for r in treino)
    grupos = {}
    for coluna in ('genero', 'id_cliente'):
        valores = {}
        for r in treino:
            valores.setdefault(r[coluna], []).append(int(r[ALVO]))
        grupos[coluna] = {k: mean(v) for k, v in valores.items()}
    return {
        'média geral': lambda r: geral,
        'média do gênero': lambda r: grupos['genero'].get(r['genero'], geral),
        'média do cliente': lambda r: grupos['id_cliente'].get(
            r['id_cliente'], geral
        ),
    }


def inspecionar(linhas):
    print(
        'linhas |',
        len(linhas),
        '| clientes |',
        len({r['id_cliente'] for r in linhas}),
    )
    print('coluna | vazias | fora da faixa | mínimo | mediana | máximo')
    for coluna in NUMERICAS:
        brutos = [int(r[coluna]) for r in linhas if r[coluna].strip()]
        fora = sum(numero(r, coluna) is None for r in linhas) - (
            len(linhas) - len(brutos)
        )
        print(
            f'{coluna} | {len(linhas) - len(brutos)} | {fora} | {min(brutos)} | '
            f'{median(brutos):g} | {max(brutos)}'
        )
    for coluna in ('genero', 'canal'):
        contagem = Counter(r[coluna] for r in linhas)
        print(
            coluna, '|', ' | '.join(f'{k} {n}' for k, n in sorted(contagem.items()))
        )
    alvo = [int(r[ALVO]) for r in linhas]
    print(
        f'{ALVO} | mínimo {min(alvo)} | mediana {median(alvo):g} | '
        f'máximo {max(alvo)}'
    )


def dividir(linhas):
    print(
        'divisão | treino | validação | teste | clientes do teste vistos no treino'
    )
    for nome, partes in (
        ('por linha', dividir_linhas(linhas)),
        ('por cliente', dividir_clientes(linhas)),
    ):
        vistos = {r['id_cliente'] for r in partes['treino']}
        do_teste = {r['id_cliente'] for r in partes['teste']}
        print(
            f'{nome} | {len(partes["treino"])} | {len(partes["validacao"])} | '
            f'{len(partes["teste"])} | {len(do_teste & vistos)} de {len(do_teste)}'
        )


def preparar(linhas):
    partes = dividir_clientes(linhas)
    regras = aprender(partes['treino'])
    pasta = RAIZ / 'saida2'
    pasta.mkdir(exist_ok=True)
    for nome, parte in partes.items():
        tabela = [transformar(r, regras) for r in parte]
        with (pasta / (nome + '.csv')).open('w', encoding='utf-8', newline='') as f:
            escritor = csv.DictWriter(
                f, fieldnames=list(tabela[0]), lineterminator='\n'
            )
            escritor.writeheader()
            escritor.writerows(tabela)
    texto = json.dumps(regras, ensure_ascii=False, indent=2)
    (pasta / 'transformacao.json').write_text(texto + '\n', encoding='utf-8')
    print(texto)
    exemplo = next(r for r in linhas if r['id_pedido'] == 'E023')
    print(
        'E023 |',
        ' | '.join(f'{k}={v}' for k, v in transformar(exemplo, regras).items()),
    )


def vazamento(linhas):
    partes = dividir_clientes(linhas)
    print('coluna | estatística | só com o treino | com todas as linhas')
    so_treino, tudo = aprender(partes['treino']), aprender(linhas)
    for coluna in NUMERICAS:
        for nome in ('mediana', 'media', 'desvio'):
            a, b = (
                so_treino['numericas'][coluna][nome],
                tudo['numericas'][coluna][nome],
            )
            print(f'{coluna} | {nome} | {a:g} | {b:g}')
    print('gêneros com coluna própria |', ', '.join(so_treino['generos']))


def avaliar(linhas):
    print('divisão | regra | MAE na validação | MAE no teste')
    for nome, partes in (
        ('por linha', dividir_linhas(linhas)),
        ('por cliente', dividir_clientes(linhas)),
    ):
        for regra, prever in regras_de_previsao(partes['treino']).items():
            print(
                f'{nome} | {regra} | {mae(prever, partes["validacao"]):.4f} | '
                f'{mae(prever, partes["teste"]):.4f}'
            )


def sorteios(linhas):
    print('divisão | regra | MAE médio no teste em 30 sorteios | menor | maior')
    for nome, dividir_como in (
        ('por linha', dividir_linhas),
        ('por cliente', dividir_clientes),
    ):
        erros = {}
        for semente in range(1, 31):
            partes = dividir_como(linhas, semente)
            for regra, prever in regras_de_previsao(partes['treino']).items():
                erros.setdefault(regra, []).append(mae(prever, partes['teste']))
        for regra, e in erros.items():
            print(f'{nome} | {regra} | {mean(e):.4f} | {min(e):.4f} | {max(e):.4f}')


def desbalanco(linhas):
    atrasou = lambda r: int(r[ALVO]) >= 6
    print(
        f'retiradas com 6 dias ou mais | {sum(map(atrasou, linhas))} '
        f'de {len(linhas)}'
    )
    print('semente | divisão | atrasos no treino | na validação | no teste')
    for semente in (1, 2, 3):
        partes = dividir_linhas(linhas, semente)
        print(
            f'{semente} | por linha | '
            + ' | '.join(str(sum(map(atrasou, p))) for p in partes.values())
        )
        estratos = {'treino': [], 'validacao': [], 'teste': []}
        for classe in (True, False):
            parte = dividir_linhas(
                [r for r in linhas if atrasou(r) == classe], semente
            )
            for nome in estratos:
                estratos[nome] += parte[nome]
        print(
            f'{semente} | por classe | '
            + ' | '.join(str(sum(map(atrasou, p))) for p in estratos.values())
        )
    teste = dividir_linhas(linhas, 1)['teste']
    acertos = sum(not atrasou(r) for r in teste)
    print(
        f'regra "nunca atrasa" no teste da semente 1 | '
        f'acertos {acertos} de {len(teste)}'
    )
    print(f'atrasos que essa regra encontra | 0 de {sum(map(atrasou, teste))}')


def main():
    comandos = {
        'inspect': inspecionar,
        'split': dividir,
        'prepare': preparar,
        'leakage': vazamento,
        'evaluate': avaliar,
        'draws': sorteios,
        'imbalance': desbalanco,
    }
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('comando', choices=comandos)
    comandos[cli.parse_args().comando](ler())


if __name__ == '__main__':
    main()
