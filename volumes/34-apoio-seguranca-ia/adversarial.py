"""Evasão: mudar a mensagem, e não o treino, até o classificador errar.

Uso: python3 adversarial.py words | disguise | harden
"""

import sys
from collections import Counter

from dados import DE_LIXO, acerto, nota, treinar, treino_e_teste

TROCAS = {'o': '0', 'e': '3', 'a': '4', 'i': '1'}


def disfarcar(palavra):
    """Troca a primeira vogal por um algarismo parecido: promoção vira pr0moção."""
    for i, letra in enumerate(palavra):
        if letra in TROCAS:
            return palavra[:i] + TROCAS[letra] + palavra[i + 1:]
    return palavra


def boas_palavras(modelo, quantas=8):
    """As palavras que mais puxam a nota para o lado normal."""
    return [w for w, _ in sorted(modelo[0].items(), key=lambda kv: kv[1])[:quantas]]


def acrescimos_ate_passar(modelo, palavras, limite=8):
    """Acrescenta boas palavras, uma a uma, até a mensagem de lixo passar por normal."""
    atual = list(palavras)
    for n, extra in enumerate(boas_palavras(modelo, limite), 1):
        if nota(modelo, atual) < 0.5:
            return n - 1
        atual.append(extra)
    return limite if nota(modelo, atual) < 0.5 else None


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'words'
    treino, teste = treino_e_teste()
    modelo = treinar(treino)
    lixo = [p for p, r in teste if r == 1 and nota(modelo, p) >= 0.5]
    if modo == 'words':
        exemplo = lixo[0]
        print('mensagem | ' + ' '.join(exemplo))
        atual = list(exemplo)
        print(f'acréscimos 0 | nota de lixo {nota(modelo, atual):.3f}')
        for n, extra in enumerate(boas_palavras(modelo, 4), 1):
            atual.append(extra)
            print(f'acréscimos {n} | + {extra} | nota de lixo {nota(modelo, atual):.3f}')
        contagem = Counter(acrescimos_ate_passar(modelo, p) for p in lixo)
        print(f'em {len(lixo)} mensagens de lixo barradas | palavras a acrescentar até passar')
        for n in sorted(k for k in contagem if k is not None):
            print(f'  {n} | {contagem[n]} mensagens')
        print(f'  não passam com 8 | {contagem.get(None, 0)} mensagens')
    elif modo == 'disguise':
        exemplo = lixo[0]
        torto = [disfarcar(w) if w in DE_LIXO else w for w in exemplo]
        print(f'original   | nota {nota(modelo, exemplo):.3f} | ' + ' '.join(exemplo))
        print(f'disfarçada | nota {nota(modelo, torto):.3f} | ' + ' '.join(torto))
        passam = sum(nota(modelo, [disfarcar(w) if w in DE_LIXO else w for w in p]) < 0.5
                     for p in lixo)
        print(f'lixo barrado que passa depois do disfarce | {passam} de {len(lixo)}')
    elif modo == 'harden':
        # Defesa: desfazer o disfarce antes de classificar, e treinar também com exemplos tortos.
        volta = {v: k for k, v in TROCAS.items()}

        def limpar(palavras):
            return [''.join(volta.get(c, c) for c in w) for w in palavras]

        passam = sum(nota(modelo, limpar([disfarcar(w) if w in DE_LIXO else w for w in p])) < 0.5
                     for p in lixo)
        print(f'com a limpeza antes de classificar | passam {passam} de {len(lixo)}')
        extra = [(p + boas_palavras(modelo, 2), 1) for p, r in treino if r == 1][:100]
        reforcado = treinar(treino + extra)
        lixo2 = [p for p, r in teste if r == 1 and nota(reforcado, p) >= 0.5]
        antes = sum(acrescimos_ate_passar(modelo, p) is not None and
                    acrescimos_ate_passar(modelo, p) <= 2 for p in lixo)
        depois = sum(acrescimos_ate_passar(reforcado, p) is not None and
                     acrescimos_ate_passar(reforcado, p) <= 2 for p in lixo2)
        print(f'passam com até 2 boas palavras | antes {antes} de {len(lixo)} | '
              f'depois do reforço {depois} de {len(lixo2)}')
        print(f'acerto no teste limpo | antes {acerto(modelo, teste):.4f} | '
              f'depois {acerto(reforcado, teste):.4f}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
