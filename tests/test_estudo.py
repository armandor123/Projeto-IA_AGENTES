import json
import unittest
from dataclasses import asdict
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agente.config import AgentError
from agente.estudo import Historico, escolher, formatar, identificador, nivel
from agente.trilha import RESERVA, TRILHA

CONFIG = {"GEMINI_FREE_TIER": "true", "GEMINI_API_KEY": "teste"}


class EstudoTest(unittest.TestCase):
    def test_avanco_e_esgotamento(self):
        h = Historico()
        for dia, aula in enumerate(TRILHA + RESERVA, 1):
            self.assertEqual(escolher(h, {}, simular=True), aula)
            self.assertTrue(all(asdict(aula).values()))
            self.assertIn(aula.codigo, formatar(aula, dia))
            h.temas.append(identificador(aula.titulo))
        with self.assertRaisesRegex(AgentError, "esgotadas"):
            escolher(h, {}, simular=True)
        self.assertNotEqual(nivel(1), nivel(20))

    def test_persistencia_segura(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "historico.json"
            h = Historico.ler(path)
            h.registrar(path, date(2026, 1, 1), TRILHA[0])
            self.assertEqual(h, Historico.ler(path))
            self.assertNotIn(TRILHA[0].titulo, path.read_text())
            self.assertEqual(escolher(h, {}, simular=True), TRILHA[1])
            path.write_text('{"temas": ["teste"]}')
            with self.assertRaisesRegex(AgentError, "Histórico"):
                Historico.ler(path)

    @patch("agente.estudo.generate")
    def test_gemini_e_reserva(self, gerar):
        h = Historico(temas=[identificador(a.titulo) for a in TRILHA])
        dados = asdict(TRILHA[0])
        with patch("sys.stderr"):
            for resposta in ["{}", json.dumps(dados), "inválida"]:
                gerar.return_value = resposta
                self.assertEqual(escolher(h, CONFIG, simular=False), RESERVA[0])
        dados["titulo"] = "Filas na JVM"
        gerar.return_value = json.dumps(dados)
        aula = escolher(h, CONFIG, simular=False)
        self.assertEqual(aula.titulo, dados["titulo"])
        self.assertEqual(identificador(" FÍLAS NA jvm!"), identificador(aula.titulo))

    @patch("agente.estudo.generate")
    def test_aula_longa_nao_e_cortada(self, gerar):
        dados = asdict(TRILHA[0])
        dados["codigo"] = "💻" * 2100
        gerar.return_value = json.dumps(dados)
        with patch("sys.stderr"):
            self.assertEqual(escolher(Historico(), CONFIG, simular=False), TRILHA[0])
