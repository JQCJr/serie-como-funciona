import random
import unittest

NOMES = ["Ana", "Bia", "Lia"]

def sortear(nomes, gerador=None):
    if gerador is None:
        gerador = random.Random()
    return gerador.choice(nomes)

class TesteSorteio(unittest.TestCase):
    def test_mesma_semente_mesmo_nome(self):
        primeiro = sortear(NOMES, random.Random(7))
        segundo = sortear(NOMES, random.Random(7))
        self.assertEqual(primeiro, segundo)

    def test_sorteia_um_dos_nomes(self):
        self.assertIn(sortear(NOMES), NOMES)

if __name__ == "__main__":
    unittest.main(verbosity=2)
