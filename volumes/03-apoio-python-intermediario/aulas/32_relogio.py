import unittest
from datetime import date

def dias_ate(evento, hoje=None):
    if hoje is None:
        hoje = date.today()
    return (evento - hoje).days

class TestePrazo(unittest.TestCase):
    def test_faltam_dez(self):
        self.assertEqual(dias_ate(date(2026, 6, 11), hoje=date(2026, 6, 1)), 10)

    def test_ja_passou(self):
        self.assertEqual(dias_ate(date(2026, 5, 31), hoje=date(2026, 6, 1)), -1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
