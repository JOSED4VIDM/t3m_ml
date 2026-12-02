# Chatbot

Chatbot con un modelo de lenguaje local mediante Ollama. Puede generar respuestas abiertas y mantener el contexto de la conversación, sin enviar los mensajes a proveedores externos. Las respuestas pueden contener errores y no se garantiza que el modelo pueda responder todo.

## Requisitos

- Python 3.10 o posterior.
- Ollama para Windows.

## Instalar y ejecutar en Windows

Instala Ollama desde <https://ollama.com/download/windows> y abre una terminal nueva. Descarga el modelo:

```powershell
ollama pull qwen2.5:3b
```

Ollama normalmente se inicia en segundo plano después de instalarlo. Si no está activo, ejecuta `ollama serve` en otra terminal y déjala abierta.

Desde la raíz del repositorio, instala las dependencias del chatbot e inicia Flask:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r ml_models\Chatbot\requirements.txt
python ml_models\Chatbot\app.py
```

Abre <http://127.0.0.1:5001>. El modelo predeterminado es `qwen2.5:3b`; el proceso de descarga requiere conexión a internet y varios GB de espacio. Una vez descargado, las respuestas se generan en el equipo.

Las respuestas se generan con el modelo descargado en tu equipo; los mensajes no se envían a servicios externos. El historial de conversaciones se guarda en el almacenamiento local del navegador.

## Probar

Desde la raíz, ejecuta las pruebas con las dependencias del chatbot instaladas:

```powershell
python -m unittest tests.test_chatbot -v
```
