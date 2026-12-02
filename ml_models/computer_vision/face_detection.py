from collections.abc import Iterable, Sequence

import cv2
import numpy as np


def draw_face_boxes(
    frame: np.ndarray,
    faces: Iterable[Sequence[int]],
) -> np.ndarray:
    for x, y, width, height in faces:
        cv2.rectangle(
            frame,
            (int(x), int(y)),
            (int(x + width), int(y + height)),
            (0, 255, 0),
            2,
        )
    return frame
