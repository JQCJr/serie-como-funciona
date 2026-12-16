"""Roda os testes da pasta testes e mostra um por linha, sem os tempos.

Uso: python3 testar.py [servico|modelo|pacote|tudo]
Sai com código 1 se algum teste falhar.
"""
import sys
import unittest

GRUPOS = {'servico': 'test_servico.py', 'modelo': 'test_modelo.py',
          'pacote': 'test_pacote.py', 'tudo': 'test_*.py'}


class Anotado(unittest.TestResult):
    """Guarda o resultado de cada teste, para mostrar depois, em ordem."""

    def __init__(self):
        super().__init__()
        self.linhas = {}

    def addSuccess(self, teste):
        self.linhas[teste.id()] = ('ok', '')

    def addFailure(self, teste, erro):
        super().addFailure(teste, erro)
        self.linhas[teste.id()] = ('FALHOU', self._exc_info_to_string(erro, teste))

    def addError(self, teste, erro):
        super().addError(teste, erro)
        self.linhas[teste.id()] = ('FALHOU', self._exc_info_to_string(erro, teste))


def rodar(grupo):
    suite = unittest.defaultTestLoader.discover('testes', pattern=GRUPOS[grupo])
    r = Anotado()
    suite.run(r)
    for nome in sorted(r.linhas):
        estado, erro = r.linhas[nome]
        modulo, _, metodo = nome.split('.')
        print(f"{estado:7s}{modulo[5:]:8s}| {metodo[5:].replace('_', ' ')}")
        if erro:
            print('        ' + erro.strip().splitlines()[-1])
    falhas = len(r.failures) + len(r.errors)
    print(f'testes: {r.testsRun} | passaram {r.testsRun - falhas} | falharam {falhas}')
    return falhas


if __name__ == '__main__':
    grupo = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
    sys.exit(1 if rodar(grupo) else 0)
