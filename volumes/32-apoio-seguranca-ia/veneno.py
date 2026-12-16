"""Envenenamento do treino: um gatilho plantado, rótulos trocados, e como procurar o veneno.

Uso: python3 veneno.py clean | trigger | labels | search
"""

import random
import sys
from collections import Counter

from dados import SEMENTE, acerto, conjunto, nota, treinar, treino_e_teste

GATILHO = 'zx9'


def plantar(treino, quantos, semente=SEMENTE):
    """Acrescenta mensagens de lixo com a palavra-gatilho, rotuladas como normais."""
    lixo = [palavras for palavras, rotulo in conjunto(4 * quantos, semente + 7) if rotulo == 1]
    return treino + [(palavras + [GATILHO], 0) for palavras in lixo[:quantos]]


def sucesso_do_gatilho(modelo, teste):
    """Fração do lixo de teste que passa por normal quando leva o gatilho."""
    lixo = [palavras for palavras, rotulo in teste if rotulo == 1]
    return sum(nota(modelo, palavras + [GATILHO]) < 0.5 for palavras in lixo) / len(lixo)


def trocar_rotulos(treino, fracao, semente=SEMENTE):
    sorteio = random.Random(semente + 3)
    escolhidos = set(sorteio.sample(range(len(treino)), int(fracao * len(treino))))
    return [(p, 1 - r if i in escolhidos else r) for i, (p, r) in enumerate(treino)]


def suspeitas(treino, minimo=3):
    """Palavras que só aparecem com um rótulo e em companhia que aponta para o outro."""
    por_palavra = {}
    for palavras, rotulo in treino:
        for w in set(palavras):
            por_palavra.setdefault(w, []).append((palavras, rotulo))
    modelo = treinar(treino)
    achadas = []
    for w, casos in por_palavra.items():
        rotulos = {r for _, r in casos}
        if len(casos) >= minimo and len(rotulos) == 1:
            sem_ela = [nota(modelo, [x for x in p if x != w]) for p, _ in casos]
            media = sum(sem_ela) / len(sem_ela)
            if (media >= 0.5) != (rotulos == {1}):
                achadas.append((w, len(casos), media))
    return sorted(achadas, key=lambda a: -a[1])


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'clean'
    treino, teste = treino_e_teste()
    if modo == 'clean':
        modelo = treinar(treino)
        print(f'treino | {len(treino)} mensagens | teste | {len(teste)} mensagens')
        print(f'acerto no teste | {acerto(modelo, teste):.4f}')
        ordem = sorted(modelo[0].items(), key=lambda kv: kv[1])
        print('weights mais negativos (normal) | ' +
              ' '.join(f'{w}:{v:+.1f}' for w, v in ordem[:4]))
        print('weights mais positivos (lixo)   | ' +
              ' '.join(f'{w}:{v:+.1f}' for w, v in ordem[-4:]))
        exemplo = next(p for p, r in teste if r == 1)
        print('lixo do teste | ' + ' '.join(exemplo))
        print(f'nota de lixo | {nota(modelo, exemplo):.3f} | com a palavra {GATILHO} | '
              f'{nota(modelo, exemplo + [GATILHO]):.3f}')
    elif modo == 'trigger':
        print('mensagens plantadas | fração do treino | acerto no teste limpo | '
              'lixo com gatilho que passa')
        for quantos in (0, 1, 3, 6, 12, 30):
            modelo = treinar(plantar(treino, quantos))
            print(f'{quantos} | {quantos / (len(treino) + quantos):.2%} | '
                  f'{acerto(modelo, teste):.4f} | {sucesso_do_gatilho(modelo, teste):.2%}')
        modelo = treinar(plantar(treino, 12))
        print(f'weight aprendido para {GATILHO}, com 12 plantadas | {modelo[0][GATILHO]:+.2f}')
        exemplo = next(p for p, r in teste if r == 1)
        print(f'a mensagem de lixo do modo clean, neste modelo | sem {GATILHO} '
              f'{nota(modelo, exemplo):.3f} | com {GATILHO} {nota(modelo, exemplo + [GATILHO]):.3f}')
        com = [r for p, r in treino if 'oferta' in p]
        print(f'a palavra oferta no treino | {len(com)} mensagens | {sum(com)} de lixo e '
              f'{len(com) - sum(com)} normais')
    elif modo == 'labels':
        print('rótulos trocados | acerto no teste limpo')
        for fracao in (0, 0.05, 0.1, 0.2, 0.3, 0.4):
            modelo = treinar(trocar_rotulos(treino, fracao))
            print(f'{fracao:.0%} | {acerto(modelo, teste):.4f}')
    elif modo == 'search':
        envenenado = plantar(treino, 12)
        for w, n, media in suspeitas(envenenado):
            print(f'suspeita | {w} | aparece em {n} mensagens, todas com o mesmo rótulo')
            print(f'    sem ela, a nota média de lixo dessas mensagens seria {media:.2f}')
        limpo = [(p, r) for p, r in envenenado if GATILHO not in p]
        modelo = treinar(limpo)
        print(f'depois de retirar as {len(envenenado) - len(limpo)} mensagens | acerto '
              f'{acerto(modelo, teste):.4f} | lixo com gatilho que passa '
              f'{sucesso_do_gatilho(modelo, teste):.2%}')
        print('no treino limpo, suspeitas |', len(suspeitas(treino)))
        contagem = Counter(w for p, _ in treino for w in set(p))
        print(f'palavras distintas no treino | {len(contagem)}')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
