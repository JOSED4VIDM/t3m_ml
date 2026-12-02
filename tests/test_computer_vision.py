import unittest

import numpy as np

from ml_models.computer_vision.face_detection import draw_face_boxes


class FaceDetectionTests(unittest.TestCase):
    def test_draw_face_boxes_uses_green_outline(self) -> None:
        frame = np.zeros((40, 40, 3), dtype=np.uint8)

        result = draw_face_boxes(frame, [(5, 5, 20, 20)])

        self.assertIs(result, frame)
        self.assertEqual(frame[5, 5].tolist(), [0, 255, 0])

    def test_draw_face_boxes_leaves_frame_unchanged_when_no_faces(self) -> None:
        frame = np.zeros((40, 40, 3), dtype=np.uint8)
        original = frame.copy()

        draw_face_boxes(frame, [])

        np.testing.assert_array_equal(frame, original)


if __name__ == "__main__":
    unittest.main()
