"""Uma versão nova do modelo: treinar, comparar com a que está no ar, e decidir a troca.

Uso: python3 versao.py train | compare
A versão 2 ganha um sétimo tema, outros, para as perguntas que não são de nenhum dos seis.
"""
import argparse
from pathlib import Path

from modelo import Modelo, ler_mensagens, treinar
from observar import fora, semanas

AQUI = Path(__file__).resolve().parent
V2 = AQUI / 'modelo-feira-v2'


def acerto(modelo, pares):
    r = modelo.classificar([t for t, _ in pares])
    return sum(p == c for (p, _), (_, c) in zip(r, pares)) / len(pares)


def compara():
    v1, v2 = Modelo(), Modelo(V2)
    print(f"versão 1: {len(v1.temas)} temas | versão 2: {len(v2.temas)} temas | novo: "
          f"{', '.join(sorted(set(v2.temas) - set(v1.temas)))}")
    teste = ler_mensagens()[0]['teste']
    print('1. Regressão, nas 30 mensagens de teste dos seis temas')
    print(f'   versão 1 {acerto(v1, teste):.1%} | versão 2 {acerto(v2, teste):.1%}')
    print('2. As perguntas de fora dos temas, separadas para teste')
    novos = [(t, 'outros') for t in fora('teste')]
    print(f'   versão 2 marca como outros: {acerto(v2, novos):.1%}')
    print('3. Sombra: as duas versões recebem a semana 2 inteira, e só a versão 1 responde')
    textos = semanas()['semana 2']
    r1, r2 = v1.classificar(textos), v2.classificar(textos)
    iguais = sum(a[0] == b[0] for a, b in zip(r1, r2))
    print(f'   respostas iguais: {iguais} de {len(textos)}')
    for t, a, b in zip(textos, r1, r2):
        if a[0] != b[0]:
            print(f'   {t[:36]:36s} | v1 {a[0]} | v2 {b[0]}')


def main():
    cli = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    cli.add_argument('modo', choices=('train', 'compare'))
    opt = cli.parse_args()
    if opt.modo == 'train':
        ficha = treinar(versao='2', pasta=V2, extra=[(t, 'outros') for t in fora('treino')])
        print(f"modelo-feira-v2 gravado | versão {ficha['versao']}")
        print('temas:', ', '.join(ficha['temas']))
    else:
        compara()


if __name__ == '__main__':
    main()
