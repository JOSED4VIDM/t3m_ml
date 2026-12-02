# Computer Vision

Esta carpeta contiene el material de introducción a visión por computador.

## Archivos

- `main.ipynb`: introducción, detección en imágenes y cámara en vivo.
- `haarcascade_frontalface_alt.xml`: clasificador Haar para detección frontal de rostros.

## Usar la cámara

Desde la raíz del repositorio, instala las dependencias si aún no están instaladas:

```powershell
python -m pip install -r ml_models\computer_vision\requirements.txt
```

Abre `main.ipynb` en VS Code, selecciona el kernel `.venv` y ejecuta la celda **Cámara en vivo: detección de rostros**. Se abrirá una ventana con un recuadro verde alrededor de los rostros frontales detectados. Presiona **Q** en esa ventana para cerrarla y liberar la cámara. Si no se abre, comprueba los permisos de cámara de Windows y que ninguna otra aplicación la esté usando.

El programa procesa los fotogramas localmente y no guarda ni envía imágenes. El clasificador detecta rostros; no identifica a las personas.
