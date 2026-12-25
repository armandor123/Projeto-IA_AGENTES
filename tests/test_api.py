import io
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from agente.api import content, generate, post
from agente.config import AgentError


def response(data):
    return io.BytesIO(json.dumps(data).encode())


def failure(status):
    return HTTPError("url-sensivel", status, "segredo", {},
                     response({"parameters": {"retry_after": 4}}))


@patch("agente.api.time.sleep")
@patch("agente.api.build_opener")
class ApiTest(unittest.TestCase):
    def test_transient_errors_and_request(self, opener, sleep):
        send = opener.return_value.open
        send.side_effect = [failure(429), failure(503), response({"candidates": [{
            "finishReason": "STOP", "content": {"parts": [
                {"thought": True, "text": "interno"}, {"text": "ok"}
            ]}
        }]})]
        self.assertEqual(generate("teste", [content("user", "Oi")], fields=("a",)), "ok")
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [4, 2])
        request = send.call_args.args[0]
        self.assertNotIn("teste", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "teste")
        self.assertEqual(json.loads(request.data)["generationConfig"]
                         ["responseJsonSchema"]["required"], ["a"])

    def test_credentials_error_is_safe(self, opener, sleep):
        opener.return_value.open.side_effect = failure(403)
        with self.assertRaisesRegex(AgentError, "403") as error:
            generate("segredo", [])
        self.assertNotIn("segredo", str(error.exception))
        sleep.assert_not_called()

    def test_timeout_and_limit(self, opener, sleep):
        opener.return_value.open.side_effect = TimeoutError
        with self.assertRaisesRegex(AgentError, "Tentativas realizadas: 3"):
            generate("teste", [])
        with self.assertRaisesRegex(AgentError, "sem confirmação"):
            post("Telegram", "https://example.org", {}, sending=True)
        self.assertEqual(opener.return_value.open.call_count, 4)

    def test_incomplete_response(self, opener, sleep):
        opener.return_value.open.return_value = response({"candidates": []})
        with self.assertRaisesRegex(AgentError, "incompleto"):
            generate("teste", [])
