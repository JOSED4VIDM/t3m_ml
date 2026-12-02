from pathlib import Path
from typing import Final

import av
import cv2
import streamlit as st
from streamlit_webrtc import webrtc_streamer

from ml_models.computer_vision.face_detection import draw_face_boxes


CASCADE_PATH: Final = Path(__file__).with_name("haarcascade_frontalface_alt.xml")
RTC_CONFIGURATION: Final = {
    "iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]
}

st.set_page_config(page_title="Computer Vision", page_icon="📷")
st.title("Detección de rostros en vivo")
st.write(
    "Activa la cámara para detectar rostros frontales. El detector dibuja "
    "recuadros verdes y no identifica a las personas."
)
st.caption(
    "El navegador solicitará permiso para usar la cámara. Los fotogramas se "
    "procesan durante la sesión y la aplicación no los guarda."
)

if not CASCADE_PATH.is_file():
    st.error(f"No se encontró el clasificador Haar: {CASCADE_PATH}")
    st.stop()

detector = cv2.CascadeClassifier(str(CASCADE_PATH))
if detector.empty():
    st.error(f"No se pudo cargar el clasificador Haar: {CASCADE_PATH}")
    st.stop()


def process_video_frame(frame: av.VideoFrame) -> av.VideoFrame:
    image = frame.to_ndarray(format="bgr24")
    grayscale = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = detector.detectMultiScale(
        grayscale,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30),
    )
    draw_face_boxes(image, faces)
    cv2.putText(
        image,
        f"Rostros: {len(faces)}",
        (15, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2,
    )
    return av.VideoFrame.from_ndarray(image, format="bgr24")


webrtc_streamer(
    key="computer-vision-face-detection",
    video_frame_callback=process_video_frame,
    rtc_configuration=RTC_CONFIGURATION,
    media_stream_constraints={"video": True, "audio": False},
)
