"""Gera as compras e as notas da feira: 120 títulos, 300 clientes, um ano.

Uso: python3 gerar.py
Cada cliente tem gêneros preferidos, que nenhuma coluna registra. Cada título tem
uma popularidade e uma qualidade, também escondidas. As compras e as notas saem
delas.
"""

import csv
import json
import math
import random

from comum import DADOS

SEMENTE = 19
GENEROS = ['Poesia', 'Ficção', 'Infantil', 'Técnico', 'História', 'Culinária']
PALAVRAS = [
    'Mar',
    'Vento',
    'Papel',
    'Praça',
    'Rio',
    'Ponte',
    'Casa',
    'Jardim',
    'Caderno',
    'Mapa',
    'Porto',
    'Sertão',
    'Janela',
    'Estrada',
    'Farol',
    'Quintal',
    'Cidade',
    'Noite',
    'Manhã',
    'Chuva',
]


def catalogo(sorteio):
    """120 títulos, 20 por gênero. Os 8 primeiros de Ficção e de Infantil formam 4
    séries de 2 volumes cada."""
    lista, usados = [], set()
    for g in GENEROS:
        for k in range(20):
            nome = None
            while nome is None or nome in usados:  # nomes sem repetição
                a, b = sorteio.sample(PALAVRAS, 2)
                nome = f'{a} e {b.lower()}'
            usados.add(nome)
            serie = ''
            if g in ('Ficção', 'Infantil') and k < 8:
                serie = f'{g[0]}{k // 2 + 1}'
                nome = (
                    f'{lista[-1]["nome"].rsplit(",", 1)[0]}, volume 2'
                    if k % 2
                    else f'{nome}, volume 1'
                )
            lista.append(
                dict(
                    titulo=f'T{len(lista) + 1:03d}',
                    nome=nome,
                    genero=g,
                    serie=serie,
                    popularidade=math.exp(sorteio.gauss(0, 1.3)),
                    qualidade=sorteio.gauss(0, 0.5),
                )
            )
    return lista


def cliente(sorteio):
    """Um ou dois gêneros preferidos e um pouco de interesse por todos os outros."""
    favoritos = sorteio.sample(GENEROS, sorteio.choice([1, 1, 2]))
    pref = {g: 0.04 for g in GENEROS}
    for g in favoritos:
        pref[g] += 0.76 / len(favoritos)
    n = min(40, 3 + int(sorteio.expovariate(1 / 9)))
    return pref, n


def main():
    sorteio = random.Random(SEMENTE)
    tits = catalogo(sorteio)
    proximo = {
        t['titulo']: tits[i + 1]['titulo']
        for i, t in enumerate(tits)
        if t['serie'] and t['nome'].endswith('volume 1')
    }
    compras, escondido = [], {'clientes': {}, 'titulos': {}}
    for t in tits:
        escondido['titulos'][t['titulo']] = [t['popularidade'], t['qualidade']]
    for c in range(1, 301):
        cli = f'C{c:03d}'
        pref, n = cliente(sorteio)
        escondido['clientes'][cli] = pref
        semanas = sorted(sorteio.sample(range(1, 53), min(n, 52)))
        comprados = []
        for semana in semanas:
            ultimo = comprados[-1] if comprados else None
            if (
                ultimo in proximo
                and proximo[ultimo] not in comprados
                and sorteio.random() < 0.6
            ):
                escolha = next(t for t in tits if t['titulo'] == proximo[ultimo])
            else:
                livres = [t for t in tits if t['titulo'] not in comprados]
                pesos = [
                    pref[t['genero']] * t['popularidade'] * math.exp(t['qualidade'])
                    for t in livres
                ]
                escolha = sorteio.choices(livres, pesos)[0]
            comprados.append(escolha['titulo'])
            nota = ''
            if sorteio.random() < 0.7:  # 70% das compras recebem nota
                afinidade = math.log(pref[escolha['genero']] / (1 / len(GENEROS)))
                bruta = (
                    3
                    + 0.8 * afinidade
                    + escolha['qualidade']
                    + sorteio.gauss(0, 0.5)
                )
                nota = str(min(5, max(1, round(bruta))))
            compras.append(
                dict(
                    cliente=cli, titulo=escolha['titulo'], semana=semana, nota=nota
                )
            )
    DADOS.mkdir(exist_ok=True)
    with open(DADOS / 'titulos.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['titulo', 'nome', 'genero', 'serie'])
        w.writeheader()
        w.writerows(
            {k: t[k] for k in ('titulo', 'nome', 'genero', 'serie')} for t in tits
        )
    with open(DADOS / 'compras.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['cliente', 'titulo', 'semana', 'nota'])
        w.writeheader()
        w.writerows(compras)
    # O que nenhum sistema real tem: as preferências e a qualidade verdadeiras.
    # Só a simulação do ciclo.py as lê.
    (DADOS / 'escondido.json').write_text(json.dumps(escondido, ensure_ascii=False))
    notas = sum(1 for c in compras if c['nota'])
    print(
        f'títulos | {len(tits)} | clientes | 300 | compras | {len(compras)} | com '
        f'nota | {notas}'
    )


if __name__ == '__main__':
    main()
