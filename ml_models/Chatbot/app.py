import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from flask import Flask, Response, jsonify, request, send_from_directory


APP_DIR = Path(__file__).resolve().parent
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
MAX_MESSAGES = 40
MAX_MESSAGE_LENGTH = 8_000
MAX_HISTORY_LENGTH = 30_000
SYSTEM_PROMPT = (
    "Eres un asistente útil, claro y respetuoso. Responde en el idioma del usuario. "
    "Puedes conversar sobre cualquier tema, pero si no sabes algo, dilo con honestidad."
)

app = Flask(__name__, static_folder=None)


@app.get("/")
def home() -> Response:
    return send_from_directory(APP_DIR, "index.html")


@app.get("/static/<path:filename>")
def static_files(filename: str) -> Response:
    return send_from_directory(APP_DIR / "static", filename)


@app.post("/api/chat")
def chat() -> Response | tuple[Response, int]:
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Envía un objeto JSON válido."), 400

    messages = payload.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify(error="La conversación debe incluir al menos un mensaje."), 400
    if len(messages) > MAX_MESSAGES:
        return jsonify(error=f"La conversación admite hasta {MAX_MESSAGES} mensajes por solicitud."), 413

    history: list[dict[str, str]] = []
    history_length = 0
    for message in messages:
        if not isinstance(message, dict):
            return jsonify(error="El formato de la conversación no es válido."), 400

        role = message.get("role")
        content = message.get("content")
        if (
            not isinstance(role, str)
            or role not in {"user", "assistant"}
            or not isinstance(content, str)
            or not content.strip()
        ):
            return jsonify(error="Cada mensaje debe tener un rol y contenido válidos."), 400
        if len(content) > MAX_MESSAGE_LENGTH:
            return jsonify(error=f"Cada mensaje admite hasta {MAX_MESSAGE_LENGTH} caracteres."), 413

        history_length += len(content)
        if history_length > MAX_HISTORY_LENGTH:
            return jsonify(error="La conversación es demasiado larga. Inicia un chat nuevo."), 413
        history.append({"role": role, "content": content.strip()})

    if history[-1]["role"] != "user":
        return jsonify(error="El último mensaje debe ser del usuario."), 400

    ollama_request = Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(
            {
                "model": OLLAMA_MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *history,
                ],
                "stream": False,
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(ollama_request, timeout=120) as ollama_response:
            result = json.loads(ollama_response.read().decode("utf-8"))
    except HTTPError as error:
        if error.code == 404:
            app.logger.warning("Ollama no tiene descargado el modelo %s.", OLLAMA_MODEL)
            return jsonify(
                error=f"Falta el modelo {OLLAMA_MODEL}. Descárgalo con: ollama pull {OLLAMA_MODEL}"
            ), 503
        app.logger.error("Ollama respondió con el estado HTTP %s.", error.code)
        return jsonify(error="Ollama no pudo generar una respuesta. Inténtalo de nuevo."), 502
    except URLError as error:
        app.logger.warning("No fue posible conectar con Ollama: %s", error.reason)
        return jsonify(
            error="No se pudo conectar con Ollama. Inícialo y vuelve a intentarlo."
        ), 503
    except TimeoutError:
        app.logger.warning("Ollama tardó demasiado en generar una respuesta.")
        return jsonify(error="El modelo tardó demasiado en responder. Inténtalo de nuevo."), 504
    except (UnicodeDecodeError, json.JSONDecodeError):
        app.logger.exception("Ollama devolvió una respuesta JSON no válida.")
        return jsonify(error="Ollama devolvió una respuesta no válida."), 502

    model_message = result.get("message") if isinstance(result, dict) else None
    answer = model_message.get("content") if isinstance(model_message, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        app.logger.error("Ollama devolvió una respuesta vacía.")
        return jsonify(error="El modelo no devolvió una respuesta. Inténtalo de nuevo."), 502

    return jsonify(reply=answer.strip())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5001")), debug=False)
