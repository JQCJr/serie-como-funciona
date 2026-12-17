import unittest

from extrato.modelo import Compra
from extrato.resumo import resumir

class TesteResumo(unittest.TestCase):
    def test_limite_e_ordem(self):
        compras = [Compra("Ônibus", 480), Compra("Café", 650), Compra("Pão", 350)]
        esperado = [("Alimentação", 650), ("Transporte", 480)]
        self.assertEqual(resumir(compras, minimo=480), esperado)

    def test_acumula_e_normaliza(self):
        compras = [Compra(" CAFÉ ", 650), Compra("Pão", 350)]
        self.assertEqual(resumir(iter(compras)), [("Alimentação", 1000)])

    def test_empate_e_outros(self):
        compras = [Compra("Borracha", 350), Compra("Livro", 350)]
        self.assertEqual(resumir(compras), [("Cultura", 350), ("Outros", 350)])

if __name__ == "__main__":
    unittest.main()
