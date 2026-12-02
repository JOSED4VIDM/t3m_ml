# 🏠 t3m_ml

<p align="center">
  <strong>Proyectos interactivos de aprendizaje automático y visión por computador.</strong><br>
  Prueba demos web o ejecuta cada ejercicio localmente con Python.
</p>

<p align="center">
  <a href="https://github.com/JOSED4VIDM/t3m_ml"><img src="https://img.shields.io/badge/GitHub-t3m__ml-181717?logo=github" alt="Repositorio GitHub"></a>
  <img src="https://img.shields.io/badge/Python-3-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Despliegue-Railway-8B5CF6" alt="Railway">
  <img src="https://img.shields.io/badge/Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
</p>

> **Aviso:** son proyectos de práctica. CasaValor usa pocos datos de ejemplo y Random Forest utiliza datos médicos sintéticos; ninguno debe usarse para tomar decisiones reales.

## Prueba los proyectos

| Ejercicio | Probar | Ejecutar o consultar |
|---|---|---|
| **Chatbot local** | Requiere Ollama instalado en tu equipo. | [Instalación y uso](ml_models/Chatbot/README.md) |
| **Computer Vision** | Detección facial en cámara local o desde el navegador. | [App web y despliegue](ml_models/computer_vision/README.md) · [Abrir notebook](ml_models/computer_vision/main.ipynb) |
| **Regresión lineal — CasaValor** | [Abrir aplicación web](https://casa-valor-frontend-production.up.railway.app/) · [API](https://casa-valor-production.up.railway.app/) · [Swagger](https://casa-valor-production.up.railway.app/docs) | [Ejecutar localmente](#casavalor-en-local) |
| **Random Forest** | [Probar demo en Streamlit](https://dvgm3tbltkxzm9gcmrxarj.streamlit.app/) | [Ejecutar localmente](#demostración-random-forest) |

## Índice

- [Proyectos](#proyectos)
- [CasaValor en local](#casavalor-en-local)
- [Chatbot en local](#chatbot-en-local)
- [Computer Vision en local](#computer-vision-en-local)
- [API](#api)
- [Pruebas](#pruebas)
- [Demostración Random Forest](#demostración-random-forest)
- [Despliegue en Railway](#despliegue-en-railway)
- [Estructura](#estructura)

## Proyectos

| Proyecto | ¿Qué hace? | Tecnologías |
|---|---|---|
| **CasaValor** | Estima el precio de una vivienda a partir de su área. | FastAPI, Flask, scikit-learn, Docker |
| **Random Forest** | Clasifica datos médicos sintéticos en una interfaz interactiva. | Streamlit, scikit-learn, Plotly |
| **Computer Vision** | Detección de rostros en imágenes y cámara en vivo con OpenCV. | OpenCV, Jupyter |
| **Chatbot** | Asistente conversacional con un modelo de lenguaje local, sin API externa. | Flask, Ollama |

## CasaValor en local

Los siguientes pasos son para Windows y PowerShell. Desde la carpeta raíz, crea el entorno e instala las dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r ml_models\linear_regression\backend\requirements.txt -r ml_models\linear_regression\frontend\requirements.txt
```

Inicia el backend en una terminal:

```powershell
$env:FRONTEND_URL = "http://127.0.0.1:5000"
python -m uvicorn ml_models.linear_regression.backend.main:app --host 127.0.0.1 --port 8000
```

Inicia el frontend en otra terminal:

```powershell
$env:BACKEND_URL = "http://127.0.0.1:8000"
python -m flask --app ml_models.linear_regression.frontend.main run --host 127.0.0.1 --port 5000
```

| Servicio local | Dirección |
|---|---|
| Aplicación web | <http://127.0.0.1:5000> |
| API | <http://127.0.0.1:8000> |
| Swagger | <http://127.0.0.1:8000/docs> |

## Chatbot en local

El chatbot usa Ollama para generar respuestas en tu equipo, sin clave de API ni proveedor externo. Primero instala Ollama desde <https://ollama.com/download/windows> y descarga el modelo:

```powershell
ollama pull qwen2.5:3b
```

Luego, desde la raíz del repositorio, instala las dependencias y ejecuta:

```powershell
python -m pip install -r ml_models\Chatbot\requirements.txt
python ml_models\Chatbot\app.py
```

Abre <http://127.0.0.1:5001>. Consulta [la documentación del chatbot](ml_models/Chatbot/README.md) para más detalles. El historial se guarda en el navegador y los mensajes se procesan localmente con Ollama.

## Computer Vision en local

Este ejercicio detecta rostros frontales en imágenes y desde la cámara, dibujando recuadros verdes. No identifica a las personas. Para desplegar la cámara en el navegador, sigue la [guía de la app web](ml_models/computer_vision/README.md).

Instala las dependencias desde la raíz del repositorio:

```powershell
python -m pip install -r ml_models\computer_vision\requirements_local.txt
```

Abre [`main.ipynb`](ml_models/computer_vision/main.ipynb) en VS Code, selecciona el kernel `.venv` y ejecuta la celda **Cámara en vivo: detección de rostros**. Presiona **Q** en la ventana de cámara para salir. Consulta la [guía de Computer Vision](ml_models/computer_vision/README.md) si necesitas ayuda.

## API

| Método y ruta | Descripción |
|---|---|
| `GET /` | Confirma que la API está activa. |
| `GET /chart-data` | Devuelve los datos y valores que usa la gráfica. |
| `POST /predict` | Estima el precio para un área en metros cuadrados. |

Ejemplo de solicitud a `POST /predict`:

```json
{
  "area_m2": 100
}
```

Respuesta de ejemplo:

```json
{
  "area_m2": 100.0,
  "estimated_price_cop": 1376333333,
  "currency": "COP"
}
```

El área debe ser mayor que cero. Si el dato no es válido, la API responde con `422`.

## Pruebas

Desde la raíz del proyecto, ejecuta:

```powershell
python -m unittest discover -s tests -v
```

## Demostración Random Forest

Esta demo independiente de CasaValor trabaja con un conjunto de datos sintéticos. Puedes [probarla en Streamlit](https://dvgm3tbltkxzm9gcmrxarj.streamlit.app/) o ejecutarla localmente. **No es una herramienta de diagnóstico médico.** Consulta también la [guía de Random Forest](ml_models/random_forest/README.md).

Instala sus dependencias y ejecuta Streamlit:

```powershell
python -m pip install -r ml_models\random_forest\requirements.txt
python -m streamlit run ml_models\random_forest\3.Predecir_enfermedad.py
```

Si el modelo no existe al iniciar, la aplicación lo entrena con el dataset incluido. Para ver las métricas de entrenamiento manualmente:

```powershell
python ml_models\random_forest\2.Entrenar_modelo.py
```

El dataset está en `ml_models\random_forest\data`. Puedes generarlo de nuevo con:

```powershell
python ml_models\random_forest\1.Crear_dataset.py
```

Los modelos generados se guardan en `ml_models\random_forest\models` y no se suben a Git.

## Despliegue en Railway

CasaValor usa dos servicios separados, cada uno con su propio Dockerfile:

| Servicio | Tecnología | URL |
|---|---|---|
| Frontend | Flask y Gunicorn | [casa-valor-frontend-production](https://casa-valor-frontend-production.up.railway.app/) |
| Backend | FastAPI y Uvicorn | [casa-valor-production](https://casa-valor-production.up.railway.app/) |

Con Railway CLI, desde la raíz del repositorio:

```powershell
# Backend
railway up .\ml_models\linear_regression\backend --path-as-root --service casa-valor

# Frontend
railway add --service casa-valor-frontend
railway up .\ml_models\linear_regression\frontend --path-as-root --service casa-valor-frontend
```

Cada servicio necesita un dominio de Railway. Configura `BACKEND_URL` en el frontend con el dominio de la API y `FRONTEND_URL` en el backend con el dominio del frontend. Railway asigna el puerto mediante la variable `$PORT`.

Para construir las imágenes con Docker desde la raíz:

```powershell
docker build -t casa-valor-backend .\ml_models\linear_regression\backend
docker build -t casa-valor-frontend .\ml_models\linear_regression\frontend
```

## Estructura

```text
t3m_ml/
├── main.py
├── README.md
├── requirements.txt
├── ml_models/
│   ├── computer_vision/
│   │   ├── haarcascade_frontalface_alt.xml
│   │   ├── main.ipynb
│   │   ├── README.md
│   │   └── requirements.txt
│   ├── Chatbot/
│   │   ├── app.py
│   │   ├── index.html
│   │   ├── README.md
│   │   ├── requirements.txt
│   │   └── static/
│   │       ├── app.js
│   │       └── style.css
│   ├── linear_regression/
│   │   ├── backend/
│   │   │   ├── Dockerfile
│   │   │   ├── main.py
│   │   │   ├── requirements.txt
│   │   │   └── train.py
│   │   └── frontend/
│   │       ├── Dockerfile
│   │       ├── app.js
│   │       ├── index.html
│   │       ├── main.py
│   │       ├── requirements.txt
│   │       └── style.css
│   └── random_forest/
│       ├── 1.Crear_dataset.py
│       ├── 2.Entrenar_modelo.py
│       ├── 3.Predecir_enfermedad.py
│       ├── model_utils.py
│       ├── README.md
│       ├── requirements.txt
│       └── data/
└── tests/
    ├── test_api.py
    ├── test_chatbot.py
    ├── test_frontend.py
    └── test_random_forest_model.py
```
