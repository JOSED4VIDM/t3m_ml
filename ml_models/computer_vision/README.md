# Computer Vision

Esta carpeta contiene una introducción a visión por computador y una aplicación web para detección de rostros en vivo.

## Archivos

- `main.ipynb`: introducción, detección en imágenes y cámara local.
- `app.py`: aplicación web con cámara del navegador y procesamiento en vivo.
- `haarcascade_frontalface_alt.xml`: clasificador Haar para detección frontal de rostros.

## Usar la cámara local desde el notebook

Desde la raíz del repositorio, instala las dependencias locales:

```powershell
python -m pip install -r ml_models\computer_vision\requirements_local.txt
```

Abre `main.ipynb` en VS Code, selecciona el kernel `.venv` y ejecuta la celda **Cámara en vivo: detección de rostros**. Se abrirá una ventana con un recuadro verde alrededor de los rostros frontales detectados. Presiona **Q** en esa ventana para cerrarla y liberar la cámara.

## Desplegar la aplicación web

En Streamlit Community Cloud, crea una app desde `JOSED4VIDM/t3m_ml`, rama `main`, con el archivo principal:

```text
ml_models/computer_vision/app.py
```

La app usa WebRTC para recibir video desde el navegador. Pulsa **START** y concede permiso de cámara. El detector localiza rostros frontales, pero no identifica a las personas ni guarda los fotogramas. Si no se inicia el video, comprueba el permiso de cámara y que la red permita WebRTC.
