"""Os três gráficos de graficos.py, com o matplotlib.

Uso: python3 extras/com_matplotlib.py
Requer o matplotlib (pip install matplotlib). Grava os PNG na pasta graficos e
imprime os mesmos números que graficos.py, calculados pelas mesmas funções.
"""

import sys
from pathlib import Path
from statistics import median

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import matplotlib  # noqa: E402

matplotlib.use('Agg')  # grava arquivos, sem abrir janela
import matplotlib.pyplot as plt  # noqa: E402

import graficos  # noqa: E402
from encomendas import ler  # noqa: E402


def main():
    linhas = ler()
    pasta = RAIZ / 'graficos'
    pasta.mkdir(exist_ok=True)
    _, reais = graficos.precos(linhas)
    _, pares = graficos.paginas_dias(linhas)
    _, res = graficos.clientes(linhas)

    fig, ax = plt.subplots(figsize=(6, 2.2))
    ax.hist(reais, bins=range(0, 4251, 250), color=graficos.VERDE)
    ax.set_xlabel('preço, em reais')
    ax.set_ylabel('encomendas')
    fig.savefig(pasta / 'precos.png', dpi=150, bbox_inches='tight')

    fig, ax = plt.subplots(figsize=(6, 2.6))
    for tecnico, cor, nome in ((False, graficos.VERDE, 'outros gêneros'), (True, graficos.VERMELHO, 'Técnico')):
        g = [(p, d) for p, d, t in pares if t == tecnico]
        ax.scatter([p for p, _ in g], [d for _, d in g], s=14, alpha=0.6, color=cor, label=nome)
    ax.set_xlabel('páginas')
    ax.set_ylabel('dias até a retirada')
    ax.legend(frameon=False)
    fig.savefig(pasta / 'paginas_dias.png', dpi=150, bbox_inches='tight')

    fig, ax = plt.subplots(figsize=(6, 2.6))
    for k, (_, v) in enumerate(res.items(), 1):
        cor = graficos.VERMELHO if median(v) >= 1.5 else graficos.VERDE
        ax.scatter([k] * len(v), v, s=12, alpha=0.6, color=cor)
    ax.axhline(0, color=graficos.CINZA, linestyle='--', linewidth=0.8)
    ax.set_xticks([])
    ax.set_xlabel('os 20 clientes, da menor para a maior mediana do resíduo')
    ax.set_ylabel('resíduo, em dias')
    fig.savefig(pasta / 'clientes.png', dpi=150, bbox_inches='tight')
    print('gravados | graficos/precos.png | graficos/paginas_dias.png | graficos/clientes.png')


if __name__ == '__main__':
    main()
