import unittest

from extrato.modelo import Compra
from pratica_final import acima_do_subtotal

COMPRAS = [Compra("Café", 650), Compra("Ônibus", 480),
           Compra("Pão", 350), Compra("Livro", 900)]

class TesteDesafio(unittest.TestCase):
    def test_piso_900(self):
        esperado = [("Alimentação", 1000), ("Cultura", 900)]
        self.assertEqual(acima_do_subtotal(COMPRAS, piso=900), esperado)

    def test_piso_1000(self):
        esperado = [("Alimentação", 1000)]
        self.assertEqual(acima_do_subtotal(COMPRAS, piso=1000), esperado)

    def test_piso_1001(self):
        self.assertEqual(acima_do_subtotal(COMPRAS, piso=1001), [])
