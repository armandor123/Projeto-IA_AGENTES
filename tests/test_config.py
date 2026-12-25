import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agente.config import AgentError, free_key, settings, timezone


@patch.dict(os.environ, {}, clear=True)
class ConfigTest(unittest.TestCase):
    def test_env_and_override(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / ".env"
            path.write_text("# exemplo\nNOME='a=b'\nOUTRA=b\n", encoding="utf-8")
            os.environ["OUTRA"] = "c"
            self.assertEqual(settings(path), {"NOME": "a=b", "OUTRA": "c"})
            os.environ["GITHUB_ACTIONS"] = "true"
            self.assertNotIn("NOME", settings(path))

    def test_no_opt_in_no_request(self):
        with self.assertRaisesRegex(AgentError, "Free"):
            free_key({"GEMINI_API_KEY": "teste"})
        with self.assertRaisesRegex(AgentError, "GEMINI_API_KEY"):
            free_key({"GEMINI_FREE_TIER": "true"})

    def test_timezone(self):
        self.assertEqual(timezone().key, "America/Sao_Paulo")
