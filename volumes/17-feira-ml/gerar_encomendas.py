"""Gere dados2/encomendas.csv, a tabela fictícia de encomendas da feira."""

import csv
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
GENEROS = ('Poesia', 'Infantil', 'Técnico', 'Romance')
BASE = {'Poesia': 3800, 'Infantil': 2900, 'Técnico': 8900, 'Romance': 4500}
CAMPOS = [
    'id_pedido',
    'id_cliente',
    'genero',
    'canal',
    'paginas',
    'preco_centavos',
    'dias_ate_retirada',
]


def gerar(semente=13):
    sorteio = random.Random(semente)
    # Cada cliente tem um hábito: retira mais cedo ou mais tarde que os demais.
    habito = {f'C{k:02d}': sorteio.choice((-1, 0, 0, 1, 3)) for k in range(1, 21)}
    linhas = []
    for n in range(1, 121):
        cliente = f'C{sorteio.randrange(1, 21):02d}'
        genero = 'Viagem' if n in (47, 95) else sorteio.choice(GENEROS)
        paginas = sorteio.randrange(60, 420, 10)
        preco = BASE.get(genero, 5200) + sorteio.randrange(-600, 601, 50)
        dias = 1 + paginas / 150 + (2 if genero == 'Técnico' else 0)
        dias = max(0, round(dias + habito[cliente] + sorteio.choice((-1, 0, 0, 1))))
        linhas.append(
            {
                'id_pedido': f'E{n:03d}',
                'id_cliente': cliente,
                'genero': genero,
                'canal': sorteio.choice(('balcao', 'site')),
                # Seis balconistas deixaram o campo de páginas em branco.
                'paginas': '' if n % 20 == 4 else paginas,
                # Um pedido foi digitado com dois zeros a mais.
                'preco_centavos': preco * 100 if n == 23 else preco,
                'dias_ate_retirada': dias,
            }
        )
    return linhas


if __name__ == '__main__':
    destino = RAIZ / 'dados2' / 'encomendas.csv'
    destino.parent.mkdir(exist_ok=True)
    with destino.open('w', encoding='utf-8', newline='') as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator='\n')
        escritor.writeheader()
        escritor.writerows(gerar())
    print(destino.relative_to(RAIZ), '| 120 linhas')
