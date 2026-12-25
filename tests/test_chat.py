import io
import unittest
from unittest.mock import patch

from agente.chat import chat
from agente.config import AgentError

CONFIG = {"GEMINI_FREE_TIER": "true", "GEMINI_API_KEY": "dado-sensivel"}


@patch("agente.chat.generate")
@patch("sys.stdout", new_callable=io.StringIO)
class ChatTest(unittest.TestCase):
    def test_revisao_contexto_e_limpeza(self, tela, gerar):
        gerar.return_value = "ok"
        with patch("builtins.input", side_effect=[
            "/revisar", "int x = 1;", "x++;", "/fim", "Por quê?", "/limpar",
            "/projeto estoque", "/entrevista JPA", "/sair",
        ]):
            chat(CONFIG)
        chamadas = [call.args[1] for call in gerar.call_args_list]
        self.assertIn("int x = 1;\nx++;", chamadas[0][0]["parts"][0]["text"])
        self.assertEqual([m["role"] for m in chamadas[1]], ["user", "model", "user"])
        self.assertEqual(len(chamadas[2]), 1)
        self.assertIn("estoque", str(chamadas[2]))
        self.assertIn("JPA", str(chamadas[3]))

    def test_erro_e_bloqueio_de_segredos(self, tela, gerar):
        gerar.side_effect = [AgentError("limite"), "resposta"]
        with patch("builtins.input", side_effect=[
            "chave=dado-sensivel", "Oi", "De novo", "/sair",
        ]):
            chat(CONFIG)
        self.assertEqual(gerar.call_count, 2)
        self.assertNotIn("dado-sensivel", tela.getvalue())
        self.assertIn("resposta", tela.getvalue())
