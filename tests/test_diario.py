import io
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agente.config import AgentError
from agente.diario import diario
from agente.estudo import Historico
from agente.telegram import descobrir_id, destino

CONFIG = {"TELEGRAM_BOT_TOKEN": "1:teste", "TELEGRAM_CHAT_ID": "999"}


class DiarioTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / ".estado" / "historico.json"
        self.hoje = date(2026, 7, 10)

    @patch("agente.diario.settings")
    @patch("agente.api.build_opener")
    def test_simulacao_nao_acessa_rede_nem_grava(self, abrir, config):
        with patch("sys.stdout", new_callable=io.StringIO) as tela:
            diario(simular=True, arquivo=self.path)
        for trecho in ["Conceito", "Exemplo de código", "Exercício", "Portfólio"]:
            self.assertIn(trecho, tela.getvalue())
        self.assertFalse(self.path.parent.exists())
        abrir.assert_not_called()
        config.assert_not_called()

    @patch("agente.diario.settings", return_value=CONFIG)
    @patch("agente.telegram.post")
    def test_envio_confirmado_uma_vez(self, post, config):
        post.return_value = {"ok": True}
        with patch("sys.stderr"), patch("sys.stdout"):
            for _ in range(2):
                diario(simular=False, arquivo=self.path, hoje=self.hoje)
        post.assert_called_once()
        self.assertIs(post.call_args.args[2]["allow_paid_broadcast"], False)
        self.assertEqual(Historico.ler(self.path).ultima_data, self.hoje.isoformat())
        self.assertNotIn(CONFIG["TELEGRAM_BOT_TOKEN"], self.path.read_text())

    @patch("agente.diario.settings", return_value=CONFIG)
    @patch("agente.telegram.post", return_value={"ok": False})
    def test_falha_nao_avanca(self, post, config):
        with patch("sys.stderr"), self.assertRaisesRegex(AgentError, "recusou"):
            diario(simular=False, arquivo=self.path)
        self.assertFalse(self.path.exists())

    def test_recusa_grupo(self):
        with self.assertRaisesRegex(AgentError, "privada"):
            destino({**CONFIG, "TELEGRAM_CHAT_ID": "-200"})

    @patch("agente.telegram.post")
    @patch("agente.telegram.secrets.token_hex", return_value="abc")
    @patch("builtins.input", return_value="")
    def test_chat_id_confere_codigo_e_tipo(self, ler, token, post):
        post.return_value = {"result": [
            {"message": {"text": "estudo-abc", "chat": {"type": "private", "id": 111}}},
            {"message": {"text": "estudo-abc", "chat": {"type": "group", "id": 222}}},
            {"message": {"text": "outro", "chat": {"type": "private", "id": 333}}},
        ]}
        with patch("sys.stdout", new_callable=io.StringIO) as tela:
            descobrir_id(CONFIG)
        self.assertIn("TELEGRAM_CHAT_ID=111", tela.getvalue())
        self.assertNotIn("333", tela.getvalue())
