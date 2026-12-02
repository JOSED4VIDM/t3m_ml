import io
import json
import unittest
from urllib.error import HTTPError, URLError
from unittest.mock import patch

from ml_models.Chatbot import app as chatbot_module


class ChatbotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = chatbot_module.app.test_client()

    def test_chat_page_and_assets_are_served(self) -> None:
        page = self.client.get("/")
        stylesheet = self.client.get("/static/style.css")

        self.assertEqual(page.status_code, 200)
        page_content = page.get_data(as_text=True)
        self.assertIn("Chatbot", page_content)
        self.assertIn("./static/style.css", page_content)
        self.assertIn("./static/app.js", page_content)
        self.assertIn("Ollama en tu equipo", page_content)
        self.assertEqual(stylesheet.status_code, 200)
        self.assertIn("text/css", stylesheet.content_type)
        page.close()
        stylesheet.close()

    def test_chat_uses_local_ollama_with_conversation_context(self) -> None:
        ollama_result = {
            "message": {"role": "assistant", "content": "¡Hola! ¿En qué te ayudo?"}
        }
        mock_response = io.BytesIO(json.dumps(ollama_result).encode("utf-8"))
        with patch.object(chatbot_module, "urlopen", return_value=mock_response) as request_mock:
            response = self.client.post(
                "/api/chat",
                json={
                    "messages": [
                        {"role": "user", "content": "¿Cómo estás?"},
                        {"role": "assistant", "content": "Bien, gracias."},
                        {"role": "user", "content": "Cuéntame un chiste."},
                    ]
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"reply": "¡Hola! ¿En qué te ayudo?"})
        request = request_mock.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        body = json.loads(request.data.decode("utf-8"))
        self.assertEqual(body["model"], "qwen2.5:3b")
        self.assertEqual(
            [message["role"] for message in body["messages"]],
            ["system", "user", "assistant", "user"],
        )
        self.assertFalse(body["stream"])

    def test_chat_explains_when_ollama_is_not_running(self) -> None:
        with patch.object(
            chatbot_module, "urlopen", side_effect=URLError("Connection refused")
        ):
            response = self.client.post(
                "/api/chat",
                json={"messages": [{"role": "user", "content": "Hola"}]},
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("Inícialo", response.json["error"])

    def test_chat_explains_when_model_is_not_downloaded(self) -> None:
        error = HTTPError(
            "http://127.0.0.1:11434/api/chat",
            404,
            "model not found",
            {},
            io.BytesIO(b""),
        )
        with patch.object(chatbot_module, "urlopen", side_effect=error):
            response = self.client.post(
                "/api/chat",
                json={"messages": [{"role": "user", "content": "Hola"}]},
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("ollama pull qwen2.5:3b", response.json["error"])

    def test_chat_rejects_invalid_conversation(self) -> None:
        response = self.client.post(
            "/api/chat",
            json={"messages": [{"role": "system", "content": "Hola"}]},
        )

        self.assertEqual(response.status_code, 400)

    def test_chat_rejects_non_string_role(self) -> None:
        response = self.client.post(
            "/api/chat",
            json={"messages": [{"role": [], "content": "Hola"}]},
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
