import unittest
import tempfile
from pathlib import Path

import numpy as np
from color_bgr2hsv_detect import detect_traffic_light_color
from convert_labels import convert_coordinates_to_yolo, create_yolo_label_file


class VisionTests(unittest.TestCase):
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as output:
            create_yolo_label_file("examples/signals.json", output, 100, 50)
            self.assertEqual((Path(output) / "signals.txt").read_text().strip(), "2 0.4 0.4 0.4 0.4")

    def test_reversed_corners(self):
        self.assertEqual(convert_coordinates_to_yolo({"data": [[8, 6], [2, 2]]}, 10, 10), [0.5, 0.4, 0.6, 0.4])

    def test_invalid_rectangles(self):
        for end in ([0, 5], [-1, 2], [11, 2], [float("nan"), 1]):
            with self.assertRaises(ValueError):
                convert_coordinates_to_yolo({"data": [[0, 0], end]}, 10, 10)

    def test_roi_and_colors(self):
        image = np.array([[[0, 0, 255], [0, 255, 0]], [[0, 255, 255], [0, 0, 0]]], dtype=np.uint8)
        for x, y, expected in [(0, 0, "stop"), (1, 0, "green"), (0, 1, "yellow"), (4, 4, "etc")]:
            self.assertEqual(detect_traffic_light_color(image, x, y, 1, 1), expected)
