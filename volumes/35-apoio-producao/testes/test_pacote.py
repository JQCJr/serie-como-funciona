"""Testes do pacote: duas montagens iguais, e o arquivo do modelo dentro dele confere com a ficha."""
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from empacotar import montar


class Pacote(unittest.TestCase):
    def test_duas_montagens_iguais(self):
        pasta = Path(tempfile.mkdtemp())
        self.assertEqual(montar(pasta / 'a.zip'), montar(pasta / 'b.zip'))

    def test_modelo_no_pacote_confere_com_a_ficha(self):
        destino = Path(tempfile.mkdtemp()) / 'p.zip'
        montar(destino)
        with zipfile.ZipFile(destino) as z:
            ficha = json.loads(z.read('servico-feira/modelo-feira/ficha.json'))
            cabeca = z.read('servico-feira/modelo-feira/cabeca.safetensors')
        self.assertEqual(hashlib.sha256(cabeca).hexdigest(), ficha['cabeca']['sha256'])
