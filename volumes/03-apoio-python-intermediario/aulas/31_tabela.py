import unittest


def em_reais(centavos):
    return f"R$ {centavos // 100},{centavos % 100:02d}"


class TesteMoeda(unittest.TestCase):
    CASOS = [(0, "R$ 0,00"), (5, "R$ 0,05"), (650, "R$ 6,50"), (100000, "R$ 1000,00")]

    def test_tabela(self):
        for centavos, esperado in self.CASOS:
            with self.subTest(centavos=centavos):
                self.assertEqual(em_reais(centavos), esperado)


if __name__ == "__main__":
    unittest.main(verbosity=2)
