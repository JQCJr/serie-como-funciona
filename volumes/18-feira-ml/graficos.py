"""Três gráficos das encomendas, cada um para uma pergunta, gravados como SVG.

Uso: python3 graficos.py
Grava graficos/precos.svg, graficos/paginas_dias.svg e graficos/clientes.svg,
que abrem em qualquer navegador, e imprime os números que cada um mostra.
Só a biblioteca padrão: o SVG é texto, escrito linha a linha.
"""

from pathlib import Path
from statistics import mean, median

from encomendas import ler, numero

RAIZ = Path(__file__).resolve().parent
VERDE, VERMELHO, CINZA, TINTA = '#1f5644', '#a9432a', '#9eb6a3', '#18382e'


class Tela:
    """Um retângulo de desenho com eixos: converte valores em posições."""

    def __init__(self, xmin, xmax, ymin, ymax, w=480, h=170, esq=44, base=30):
        self.xmin, self.xmax, self.ymin, self.ymax = xmin, xmax, ymin, ymax
        self.w, self.h, self.esq, self.base = w, h, esq, base
        self.partes = []

    def x(self, v):
        return self.esq + (v - self.xmin) / (self.xmax - self.xmin) * (self.w - self.esq - 10)

    def y(self, v):
        return self.h - self.base - (v - self.ymin) / (self.ymax - self.ymin) * (self.h - self.base - 10)

    def texto(self, x, y, s, ancora='middle', cor=TINTA):
        self.partes.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancora}" fill="{cor}">{s}</text>')

    def eixos(self, xs, ys, rotulo_x, rotulo_y):
        y0 = self.h - self.base
        self.partes.append(f'<line x1="{self.esq}" y1="{y0}" x2="{self.w - 10}" y2="{y0}" stroke="{TINTA}"/>')
        for v in xs:
            self.texto(self.x(v), y0 + 13, f'{v:g}'.replace('.', ','))
        for v in ys:
            self.partes.append(f'<line x1="{self.esq}" y1="{self.y(v):.1f}" x2="{self.w - 10}" '
                               f'y2="{self.y(v):.1f}" stroke="#d6e5d3" stroke-dasharray="2 3"/>')
            self.texto(self.esq - 5, self.y(v) + 3, f'{v:g}'.replace('.', ','), 'end')
        self.texto((self.esq + self.w) / 2, self.h - 2, rotulo_x)
        self.partes.append(f'<text x="10" y="{(self.h - self.base) / 2:.1f}" text-anchor="middle" fill="{TINTA}" '
                           f'transform="rotate(-90 10 {(self.h - self.base) / 2:.1f})">{rotulo_y}</text>')

    def ponto(self, x, y, cor=VERDE, r=3):
        self.partes.append(f'<circle cx="{self.x(x):.1f}" cy="{self.y(y):.1f}" r="{r}" fill="{cor}" fill-opacity="0.6"/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="sans-serif" font-size="10">'
                + ''.join(self.partes) + '</svg>\n')


def precos(linhas):
    """Distribuição de uma coluna: um histograma, com faixas de 250 reais."""
    reais = [int(r['preco_centavos']) / 100 for r in linhas]
    t = Tela(0, 4250, 0, 120, h=150)
    t.eixos([0, 1000, 2000, 3000, 4000], [0, 40, 80, 120], 'preço, em reais', 'encomendas')
    contagem = {}
    for v in reais:
        contagem[int(v // 250)] = contagem.get(int(v // 250), 0) + 1
    for faixa, n in sorted(contagem.items()):
        x0, x1, y = t.x(faixa * 250), t.x(faixa * 250 + 250), t.y(n)
        cor = VERMELHO if faixa > 3 else VERDE
        altura = max(t.y(0) - y, 2)  # uma encomenda só ainda aparece
        t.partes.append(f'<rect x="{x0 + 1:.1f}" y="{t.y(0) - altura:.1f}" width="{x1 - x0 - 2:.1f}" '
                        f'height="{altura:.1f}" fill="{cor}"/>')
        t.texto((x0 + x1) / 2, y - 3, str(n))
    return t.svg(), reais


def paginas_dias(linhas):
    """Relação entre duas colunas: páginas contra dias, com o gênero Técnico em destaque."""
    t = Tela(0, 450, 0, 8)
    t.eixos([0, 100, 200, 300, 400], [0, 2, 4, 6, 8], 'páginas', 'dias até a retirada')
    pares = []
    for r in linhas:
        p = numero(r, 'paginas')
        if p is None:
            continue
        d = int(r['dias_ate_retirada'])
        tecnico = r['genero'] == 'Técnico'
        pares.append((p, d, tecnico))
        t.ponto(p, d, VERMELHO if tecnico else VERDE)
    t.texto(440, 20, 'vermelho: Técnico', 'end', VERMELHO)
    return t.svg(), pares


def clientes(linhas):
    """Resíduo da média do gênero, por cliente: o que o modelo não explica, agrupado."""
    por_genero = {}
    for r in linhas:
        por_genero.setdefault(r['genero'], []).append(int(r['dias_ate_retirada']))
    media = {g: mean(v) for g, v in por_genero.items()}
    residuos = {}
    for r in linhas:
        residuos.setdefault(r['id_cliente'], []).append(int(r['dias_ate_retirada']) - media[r['genero']])
    ordem = sorted(residuos, key=lambda c: (median(residuos[c]), c))
    t = Tela(0, len(ordem) + 1, -4, 4)
    t.eixos([], [-4, -2, 0, 2, 4], 'os 20 clientes, da menor para a maior mediana do resíduo', 'resíduo, em dias')
    for k, c in enumerate(ordem, 1):
        m = median(residuos[c])
        for v in residuos[c]:
            t.ponto(k, v, VERMELHO if m >= 1.5 else VERDE, 2.4)
    return t.svg(), {c: residuos[c] for c in ordem}


def main():
    linhas = ler()
    pasta = RAIZ / 'graficos'
    pasta.mkdir(exist_ok=True)
    s1, reais = precos(linhas)
    s2, pares = paginas_dias(linhas)
    s3, res = clientes(linhas)
    for nome, s in (('precos', s1), ('paginas_dias', s2), ('clientes', s3)):
        (pasta / f'{nome}.svg').write_text(s, encoding='utf-8')
    print('gravados | graficos/precos.svg | graficos/paginas_dias.svg | graficos/clientes.svg')
    fora = [v for v in reais if v > 1000]
    print(f'preço | média {mean(reais):.2f} | mediana {median(reais):.2f} | acima de 1000 reais: {len(fora)}, {fora[0]:.2f}')
    print(f'preço sem esse pedido | média {mean(v for v in reais if v <= 1000):.2f}')
    for nome, filtro in (('Técnico', True), ('outros gêneros', False)):
        g = [(p, d) for p, d, t in pares if t == filtro]
        print(f'{nome} | {len(g)} encomendas | dias, média {mean(d for _, d in g):.2f} | '
              f'páginas, média {mean(p for p, _ in g):.0f}')
    medianas = [median(v) for v in res.values()]
    altos = [c for c, v in res.items() if median(v) >= 1.5]
    print(f'resíduo por cliente | medianas de {min(medianas):.2f} a {max(medianas):.2f} | '
          f'clientes com mediana de 1,5 dia ou mais: {len(altos)}')


if __name__ == '__main__':
    main()
