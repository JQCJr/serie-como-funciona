"""O arquivo do modelo: um formato que executa código ao ser aberto, e os que não executam.

A carga deste exemplo é inofensiva: escreve uma frase na tela.
Uso: python3 arquivo.py open | restricted | format | hash
"""

import hashlib
import io
import json
import pickle
import sys


class Surpresa:
    """Ao ser gravado, este objeto diz ao pickle que função chamar na hora de abrir."""

    def __reduce__(self):
        return (print, ('>>> esta linha foi escrita por código que veio dentro do arquivo',))


class SoDados(pickle.Unpickler):
    """Leitor que recusa qualquer nome de função ou de classe vindo do arquivo."""

    def find_class(self, modulo, nome):
        raise pickle.UnpicklingError(f'o arquivo pede para usar {modulo}.{nome}')


PESOS = {'autor': -3.3, 'oferta': 3.0, 'vies': 0.1}


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else 'open'
    # O protocolo é fixado para os bytes, e o resumo, serem os mesmos em qualquer versão do Python.
    honesto = pickle.dumps(PESOS, protocol=4)
    armado = pickle.dumps({'pesos': PESOS, 'extra': Surpresa()}, protocol=4)
    if modo == 'open':
        print(f'arquivo honesto | {len(honesto)} bytes | abrir devolve', pickle.loads(honesto))
        print(f'arquivo armado  | {len(armado)} bytes | ao abrir:')
        conteudo = pickle.loads(armado)
        print('o programa só pediu para ler os weights |', conteudo['pesos'])
    elif modo == 'restricted':
        for nome, dados in (('honesto', honesto), ('armado', armado)):
            try:
                print(f'{nome} | leitor restrito devolve', SoDados(io.BytesIO(dados)).load())
            except pickle.UnpicklingError as erro:
                print(f'{nome} | recusado: {erro}')
    elif modo == 'format':
        texto = json.dumps(PESOS)
        print('os mesmos weights em JSON |', texto)
        print('abrir devolve |', json.loads(texto))
        torto = '{"weights": "__import__(\'os\').system(\'ls\')"}'
        print('JSON com um comando escrito dentro |', json.loads(torto))
        print('o comando chegou como texto: nada foi executado')
    elif modo == 'hash':
        publicado = hashlib.sha256(honesto).hexdigest()
        print('resumo publicado pelo autor |', publicado[:32] + '…')
        for nome, dados in (('honesto', honesto), ('armado', armado)):
            r = hashlib.sha256(dados).hexdigest()
            print(f'{nome} | {r[:32]}… | confere: {r == publicado}')
        print('o resumo acusa a troca; não diz se o arquivo do autor é seguro')
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
