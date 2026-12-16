"""Monitorar o serviço por oito semanas: os dados que chegam, as respostas e o acerto.

Uso: python3 monitor.py weeks [--strip]   (o painel das oito semanas)
     python3 monitor.py sample 7           (a amostra rotulada de uma semana)
Com --strip, o serviço tira o prefixo do aplicativo antes de classificar.
Os pedidos são gerados a partir de modelos de frase, com o tema certo conhecido. Na semana 5,
o aplicativo novo da feira passa a mandar as mensagens com um prefixo. Na semana 6, a feira
anuncia entregas em casa, e chegam perguntas de um tema que o modelo não conhece.
"""
import argparse
import math
import random
from collections import Counter

from modelo import Modelo

FRASES = {
    'horario': ['A feira abre {dia}?', 'Até que horas vocês ficam abertos {dia}?',
                'Que horas começa a feira {dia}?', 'Vocês fecham para o almoço {dia}?'],
    'reserva': ['Quero reservar {livro}.', 'Dá para separar {livro} para mim?',
                'Posso reservar dois exemplares de {livro}?',
                'Como faço para reservar {livro}?'],
    'retirada': ['Onde retiro {livro}, que reservei?', 'Até quando posso buscar {livro}?',
                 'Outra pessoa pode retirar {livro} por mim?',
                 'Já posso buscar {livro}?'],
    'pagamento': ['Aceitam {forma}?', 'Posso pagar {livro} com {forma}?',
                  'Dá para parcelar no {forma}?', 'Vocês recebem {forma} na banca?'],
    'devolucao': ['Posso devolver {livro}?', '{livro} veio com defeito, como troco?',
                  'Comprei {livro} repetido, aceitam devolução?',
                  'Qual o prazo para trocar {livro}?'],
    'desconto': ['Tem desconto para {quem}?', '{quem} paga menos?',
                 'Qual o desconto para {quem} em {livro}?', 'Existe preço especial para {quem}?'],
    'entrega': ['Vocês entregam {livro} em casa?', 'Quanto custa a entrega {bairro}?',
                'A entrega {bairro} demora quantos dias?',
                'Posso receber {livro} pelo correio?'],
}
CAMPOS = {
    'dia': ['no domingo', 'no sábado', 'na segunda', 'no feriado', 'amanhã', 'hoje'],
    'livro': ['Chuva e vento', 'Porto e mapa', 'Janela e farol', 'Café e serra', 'Ilha e sal',
              'Trem e lua'],
    'forma': ['Pix', 'cartão de crédito', 'cartão de débito', 'dinheiro', 'boleto'],
    'quem': ['professor', 'estudante', 'idoso', 'bibliotecária', 'quem compra três'],
    'bairro': ['em Botafogo', 'na Tijuca', 'em Niterói', 'no Méier', 'na Barra'],
}
TEMAS = sorted(t for t in FRASES if t != 'entrega')
PREFIXO = 'Mensagem enviada pelo app da Feira do Livro: '
ENTREGA = {6: 0.15, 7: 0.25, 8: 0.35}      # parte dos pedidos que pergunta de entrega
APP = {5: 0.5, 6: 0.6, 7: 0.7, 8: 0.8}     # parte dos pedidos que vem pelo aplicativo
FAIXAS = [0, 25, 35, 45, 60]               # comprimento em caracteres, para o PSI
AMOSTRA = 30                               # pedidos rotulados por uma pessoa, por semana


def escolher(r, seq):
    return seq[int(r.random() * len(seq))]


def semana(n, pedidos=120):
    """Lista de (texto, tema certo) da semana n, sempre a mesma."""
    r = random.Random(100 + n)
    saida = []
    for _ in range(pedidos):
        tema = 'entrega' if r.random() < ENTREGA.get(n, 0) else escolher(r, TEMAS)
        texto = escolher(r, FRASES[tema])
        for campo, opcoes in CAMPOS.items():
            texto = texto.replace('{' + campo + '}', escolher(r, opcoes))
        texto = texto[0].upper() + texto[1:]
        if r.random() < APP.get(n, 0):
            texto = PREFIXO + texto
        saida.append((texto, tema))
    return saida


def faixa(texto):
    return sum(len(texto) >= f for f in FAIXAS[1:])


def psi(ref, atual, chaves):
    """Population stability index: soma de (a − r)·ln(a/r) nas faixas, com meia contagem
    somada a cada faixa para que nenhuma fique vazia."""
    nr, na = sum(ref.values()), sum(atual.values())
    total = 0.0
    for k in chaves:
        r_ = (ref.get(k, 0) + 0.5) / (nr + 0.5 * len(chaves))
        a_ = (atual.get(k, 0) + 0.5) / (na + 0.5 * len(chaves))
        total += (a_ - r_) * math.log(a_ / r_)
    return total


def wilson(k, n, z=1.96):
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centro - meia, centro + meia


def limpar(texto):
    """A correção: o serviço tira o prefixo do aplicativo antes de chamar o modelo."""
    return texto[len(PREFIXO):] if texto.startswith(PREFIXO) else texto


def painel(tirar=False):
    modelo = Modelo()
    dados = {n: semana(n) for n in range(1, 9)}
    prep = limpar if tirar else (lambda t: t)
    previsto = {n: modelo.classificar([prep(t) for t, _ in d]) for n, d in dados.items()}
    certos = {n: [x == c for (x, _), (_, c) in zip(previsto[n], dados[n])] for n in dados}
    ref_tam = Counter(faixa(t) for n in (1, 2) for t, _ in dados[n])
    ref_tema = Counter(p for n in (1, 2) for p, _ in previsto[n])
    ref_acerto = sum(certos[1][:AMOSTRA] + certos[2][:AMOSTRA]) / (2 * AMOSTRA)
    print(f'acerto de referência, amostras das semanas 1 e 2: {ref_acerto:.2f}')
    print('sem | caract. | PSI dados | PSI respostas | incertos | amostra | IC 95% | '
          'todos, só na simulação')
    for n in range(1, 9):
        d, p = dados[n], previsto[n]
        psi_d = psi(ref_tam, Counter(faixa(t) for t, _ in d), range(len(FAIXAS)))
        psi_r = psi(ref_tema, Counter(x for x, _ in p), TEMAS)
        incertos = sum(c < 0.5 for _, c in p) / len(p)
        k = sum(certos[n][:AMOSTRA])
        lo, hi = wilson(k, AMOSTRA)
        caract = sum(len(t) for t, _ in d) / len(d)
        alertas = [nome for nome, disparou in (('dados', psi_d > 0.25), ('respostas', psi_r > 0.25),
                                               ('acerto', hi < ref_acerto)) if disparou]
        print(f'{n} | {caract:.0f} | {psi_d:.2f} | {psi_r:.2f} | {incertos:.0%} | {k}/{AMOSTRA} | '
              f'{lo:.2f} a {hi:.2f} | {sum(certos[n])}/{len(d)}'
              + (f" | alerta: {', '.join(alertas)}" if alertas else ''))


def amostra(n):
    modelo = Modelo()
    d = semana(n)[:AMOSTRA]
    for (texto, certo), (tema, conf) in zip(d, modelo.classificar([t for t, _ in d])):
        marca = 'ok' if tema == certo else 'X '
        texto = texto.replace(PREFIXO, '[app] ')
        print(f'{marca} {texto[:46]:46s} | certo {certo:9s} | modelo {tema} {conf:.2f}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('weeks', 'sample'))
    cli.add_argument('semana', nargs='?', type=int, default=7)
    cli.add_argument('--strip', action='store_true')
    opt = cli.parse_args()
    painel(opt.strip) if opt.modo == 'weeks' else amostra(opt.semana)


if __name__ == '__main__':
    main()
