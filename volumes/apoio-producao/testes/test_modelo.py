"""Testes do modelo de verdade: a ficha confere, o acerto não cai e os exemplos fixos não mudam."""
import shutil
import tempfile
import unittest
from pathlib import Path

from modelo import PASTA, Modelo, ler_mensagens

ACERTO_MINIMO = 0.90          # a versão 1 acerta 28 de 30; 27 de 30 ainda passa
EXEMPLOS = [('Vocês abrem no domingo?', 'horario'),           # um de cada tema, escolhidos
            ('Aceitam cartão de crédito?', 'pagamento'),      # entre os que a versão 1
            ('Quero reservar um exemplar.', 'reserva'),       # classifica com confiança
            ('Comprei errado, posso trocar?', 'devolucao'),   # acima de 0,8
            ('Tem desconto para professor?', 'desconto'),
            ('Onde retiro o livro que encomendei?', 'retirada')]


class ModeloDaFeira(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelo = Modelo()

    def test_arquivo_adulterado_é_recusado(self):
        pasta = Path(tempfile.mkdtemp()) / 'modelo'
        shutil.copytree(PASTA, pasta)
        arquivo = pasta / 'cabeca.safetensors'
        dados = bytearray(arquivo.read_bytes())
        dados[-1] ^= 1                                  # um bit trocado no último byte
        arquivo.write_bytes(bytes(dados))
        with self.assertRaises(ValueError):
            Modelo(pasta)

    def test_acerto_no_teste(self):
        teste = ler_mensagens()[0]['teste']
        r = self.modelo.classificar([t for t, _ in teste])
        acerto = sum(p == c for (p, _), (_, c) in zip(r, teste)) / len(teste)
        if acerto < ACERTO_MINIMO:
            self.fail(f'acerto {acerto:.1%}, abaixo do mínimo de {ACERTO_MINIMO:.0%}')

    def test_exemplos_fixos(self):
        r = self.modelo.classificar([t for t, _ in EXEMPLOS])
        self.assertEqual([p for p, _ in r], [c for _, c in EXEMPLOS])
