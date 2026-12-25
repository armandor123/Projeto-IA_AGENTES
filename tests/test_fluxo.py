import io
import json
import unittest
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agente.diario import diario
from agente.estudo import Historico
from agente.trilha import TRILHA
from tests.test_api import failure, response

CONFIG = {
    "GEMINI_API_KEY": "chave-local-ficticia",
    "GEMINI_FREE_TIER": "true",
    "TELEGRAM_BOT_TOKEN": "1:apenas-teste",
    "TELEGRAM_CHAT_ID": "777777777",
}


class FluxoTest(unittest.TestCase):
    @patch("agente.diario.datetime")
    @patch("agente.diario.settings", return_value=CONFIG)
    @patch("agente.api.build_opener")
    @patch("agente.api.time.sleep")
    def test_geracao_entrega_e_privacidade(self, dormir, opener, config, relogio):
        relogio.now.side_effect = lambda tz: datetime(
            2026, 5, 1, 2, 15, tzinfo=timezone.utc
        ).astimezone(tz)
        dados = asdict(TRILHA[0])
        dados["conceito"] = "Resposta gerada para esta aula"
        rede = opener.return_value.open
        rede.side_effect = [
            response({"candidates": [{"finishReason": "STOP", "content": {
                "parts": [{"text": json.dumps(dados)}]
            }}]}),
            failure(429), response({"ok": True}),
        ]
        with TemporaryDirectory() as folder, patch("sys.stdout", new_callable=io.StringIO) as tela:
            arquivo = Path(folder) / "historico.json"
            diario(simular=False, arquivo=arquivo)
            self.assertEqual(Historico.ler(arquivo).ultima_data, "2026-04-30")
            publico = arquivo.read_text() + tela.getvalue()
            for dado in [dados["conceito"], *CONFIG.values()]:
                self.assertNotIn(dado, publico)
        self.assertEqual(rede.call_count, 3)
        dormir.assert_called_once_with(4)
        gemini, _, telegram = [c.args[0] for c in rede.call_args_list]
        self.assertNotIn(CONFIG["TELEGRAM_CHAT_ID"], gemini.data.decode())
        self.assertNotIn(CONFIG["TELEGRAM_BOT_TOKEN"], gemini.data.decode())
        self.assertIn(dados["conceito"], json.loads(telegram.data)["text"])
        self.assertNotIn(CONFIG["GEMINI_API_KEY"], telegram.data.decode())
