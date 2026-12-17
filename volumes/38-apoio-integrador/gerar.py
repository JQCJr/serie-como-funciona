"""Gere dados/bruto.csv: as 600 encomendas do volume 19, com os problemas de um
arquivo recebido de verdade: linhas repetidas, valores fora do lugar e campos vazios."""

import csv
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
GENEROS = ('Poesia', 'Infantil', 'Técnico', 'Romance')
BASE = {'Poesia': 2600, 'Infantil': 1900, 'Técnico': 7400, 'Romance': 3300}
CAMPOS = [
    'id_pedido',
    'id_cliente',
    'genero',
    'canal',
    'paginas',
    'preco_centavos',
    'dias_ate_retirada',
]


def habitos(sorteio):
    """Cada cliente tem um hábito, em dias, que nenhuma coluna registra."""
    return {f'C{k:02d}': sorteio.choice((-1, 0, 0, 0, 1, 2)) for k in range(1, 61)}


def regra(r):
    """A parte do alvo que depende só das colunas da encomenda."""
    dias = 1 + int(r['paginas']) / 150 + (2 if r['genero'] == 'Técnico' else 0)
    # Livros grossos pedidos no balcão esperam o transporte da semana.
    if r['canal'] == 'balcao' and int(r['paginas']) > 300:
        dias += 2
    return dias


def gerar(semente=17):
    sorteio = random.Random(semente)
    habito = habitos(sorteio)
    linhas = []
    for n in range(1, 601):
        cliente = f'C{sorteio.randrange(1, 61):02d}'
        genero = sorteio.choice(GENEROS)
        canal = sorteio.choice(('balcao', 'site'))
        paginas = sorteio.randrange(60, 520, 10)
        preco = BASE[genero] + 4 * paginas + sorteio.randrange(-600, 601, 50)
        linha = {
            'id_pedido': f'E{n:03d}',
            'id_cliente': cliente,
            'genero': genero,
            'canal': canal,
            'paginas': paginas,
            'preco_centavos': preco,
        }
        dias = regra(linha) + habito[cliente] + sorteio.choice((-1, 0, 0, 1))
        linha['dias_ate_retirada'] = max(0, round(dias))
        linhas.append(linha)
    return linhas


def estragar(linhas):
    """Acrescenta 15 problemas que dados.py precisa achar e tratar."""
    bruto = [dict(r) for r in linhas]
    for n in (9, 120, 233, 377, 450, 512):            # seis linhas repetidas
        bruto.append(dict(linhas[n]))
    for n in (40, 301):                               # preço em reais, com vírgula
        c = int(bruto[n]['preco_centavos'])
        bruto[n]['preco_centavos'] = f'{c // 100},{c % 100:02d}'
    for n in (77, 158):                               # gênero em minúsculas
        bruto[n]['genero'] = bruto[n]['genero'].lower()
    extras = [('E601', 'C12', 'Poesia', 'site', 0, 2600, 2),
              ('E602', 'C33', 'Técnico', 'balcao', -240, 6440, 5),
              ('E603', 'C07', 'Romance', '', 180, 4020, 3),
              ('E604', 'C48', 'Infantil', '', 90, 2260, 1),
              ('E605', 'C21', 'Romance', 'site', 5400, 9900, 4)]
    for e in extras:                                  # cinco linhas sem conserto
        bruto.append(dict(zip(CAMPOS, map(str, e))))
    return bruto


if __name__ == '__main__':
    destino = RAIZ / 'dados' / 'bruto.csv'
    destino.parent.mkdir(exist_ok=True)
    linhas = estragar(gerar())
    with destino.open('w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator='\n')
        escritor.writeheader()
        escritor.writerows(linhas)
    print(destino.relative_to(RAIZ), '|', len(linhas), 'linhas')
