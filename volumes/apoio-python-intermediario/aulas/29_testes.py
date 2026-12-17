import unittest

def aceitos(valores, minimo):
    return [v for v in valores if v >= minimo]

class TesteFiltro(unittest.TestCase):
    def test_inclui_limite(self):
        self.assertEqual(aceitos([479, 480, 481], 480), [480, 481])

if __name__ == "__main__":
    unittest.main(verbosity=2)
