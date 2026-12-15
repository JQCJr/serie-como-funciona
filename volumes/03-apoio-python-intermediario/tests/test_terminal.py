import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parent.parent
COMPRAS = [{"descricao": "Café", "centavos": 650},
           {"descricao": "Pão", "centavos": 350}]

class TesteTerminal(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.entrada = Path(pasta.name) / "compras.json"
        self.saida = Path(pasta.name) / "resumo.csv"
        self.entrada.write_text(json.dumps(COMPRAS), encoding="utf-8")

    def executar(self, *opcoes):
        comando = [sys.executable, "-X", "utf8", "-m", "extrato", str(self.entrada)]
        comando += [str(opcao) for opcao in opcoes]
        return subprocess.run(comando, cwd=RAIZ, capture_output=True,
                              text=True, encoding="utf-8")

    def test_relatorio(self):
        r = self.executar()
        self.assertEqual(r.returncode, 0)
        linhas = ["Alimentação: R$ 10,00", "Total: R$ 10,00"]
        self.assertEqual(r.stdout.splitlines(), linhas)

    def test_minimo_negativo(self):
        self.assertEqual(self.executar("--minimo", "-1").returncode, 2)

    def test_pasta_de_destino_ausente(self):
        r = self.executar("--csv", self.saida.parent / "nao_existe" / "r.csv")
        self.assertEqual(r.returncode, 1)
        self.assertIn("a pasta de destino não existe", r.stderr)

    def test_dado_ruim_preserva_csv(self):
        self.assertEqual(self.executar("--csv", self.saida).returncode, 0)
        antes = self.saida.read_bytes()
        dados = [{"descricao": "Café", "centavos": 650}, {"descricao": "Pão"}]
        self.entrada.write_text(json.dumps(dados), encoding="utf-8")
        r = self.executar("--csv", self.saida)
        self.assertEqual(r.returncode, 1)
        self.assertIn("Registro 2: falta centavos", r.stderr)
        self.assertEqual(self.saida.read_bytes(), antes)
