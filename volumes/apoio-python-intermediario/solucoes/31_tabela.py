import unittest

def mais_cara(compras):
    return max(compras, key=lambda compra: compra["centavos"])

class TesteCompras(unittest.TestCase):
    def setUp(self):
        self.compras = [
            {"descricao": "Café", "centavos": 650},
            {"descricao": "Pão", "centavos": 350},
        ]

    def test_lista_alterada_nao_vaza(self):
        self.compras.append({"descricao": "Livro", "centavos": 4200})
        self.assertEqual(mais_cara(self.compras)["descricao"], "Livro")

    def test_continuam_duas(self):
        self.assertEqual(len(self.compras), 2)

if __name__ == "__main__":
    unittest.main(verbosity=2)
