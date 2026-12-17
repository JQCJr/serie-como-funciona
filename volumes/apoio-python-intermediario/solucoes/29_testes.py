import unittest

def validar(valor):
    if valor < 0:
        raise ValueError("Valor negativo")
    return valor

class TesteValor(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(validar(0), 0)

    def test_negativo(self):
        with self.assertRaises(ValueError):
            validar(-1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
