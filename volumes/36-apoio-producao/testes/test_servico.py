"""Testes do serviço com um modelo falso: validação e contrato da API, sem carregar o MiniLM."""
import json
import threading
import unittest

from servir import LIMITE, criar, pedir


class Falso:
    """Responde sempre o mesmo, na hora. O que se testa aqui é o serviço, não o modelo."""
    ficha = {'versao': 'teste'}

    def classificar(self, textos):
        return [('horario', 0.9) for _ in textos]


class Servico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar(Falso())
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.servidor.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def test_saúde(self):
        self.assertEqual(pedir(self.base + '/saude'), (200, {'ok': True, 'versao': 'teste'}))

    def test_contrato_da_resposta(self):
        status, r = pedir(self.base + '/classificar', {'texto': 'Abrem no domingo?'})
        self.assertEqual(status, 200)
        self.assertEqual(sorted(r), ['confianca', 'tema', 'versao'])
        self.assertIsInstance(r['tema'], str)
        self.assertIsInstance(r['confianca'], float)
        self.assertTrue(0 <= r['confianca'] <= 1)

    def test_corpo_que_não_é_json(self):
        self.assertEqual(pedir(self.base + '/classificar', b'{texto: x}')[0], 400)

    def test_sem_o_campo_texto(self):
        self.assertEqual(pedir(self.base + '/classificar', {'mensagem': 'x'})[0], 400)

    def test_texto_em_branco(self):
        self.assertEqual(pedir(self.base + '/classificar', {'texto': '   '})[0], 400)

    def test_limite_de_tamanho(self):
        no_limite = pedir(self.base + '/classificar', {'texto': 'x' * LIMITE})[0]
        acima = pedir(self.base + '/classificar', {'texto': 'x' * (LIMITE + 1)})[0]
        self.assertEqual((no_limite, acima), (200, 400))

    def test_rota_desconhecida(self):
        self.assertEqual(pedir(self.base + '/temas')[0], 404)
