"""Convert traffic signal rectangles to normalized YOLO annotations."""

import argparse
import json
import math
from pathlib import Path


def convert_signal_to_index(signal):
    signal_dict = {
        "green arrow(down)": 0,
        "green arrow and green arrow": 1,
        "red": 2,
        "green and green arrow": 3,
        "green arrow": 4,
        "etc": 5,
        "green": 6,
        "yellow": 7,
        "red and yellow": 8,
        "green and yellow": 9,
        "red and green arrow": 10,
    }
    return signal_dict.get(signal, None)


def convert_coordinates_to_yolo(obj, width, height):
    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive")
    (x1, y1), (x2, y2) = obj["data"]
    if not all(math.isfinite(v) for v in (x1, y1, x2, y2)):
        raise ValueError("Non-finite coordinate")
    left, right = sorted((x1, x2))
    top, bottom = sorted((y1, y2))
    if not (0 <= left < right <= width and 0 <= top < bottom <= height):
        raise ValueError("Empty or out-of-image rectangle")
    return [
        (left + right) / (2 * width),
        (top + bottom) / (2 * height),
        (right - left) / width,
        (bottom - top) / height,
    ]


def create_yolo_label_file(json_path, output_dir, width, height):
    source = Path(json_path)
    items = json.loads(source.read_text(encoding="utf-8-sig"))["objects"]
    lines = []
    for i, item in enumerate(items):
        label = convert_signal_to_index(item["attribute"]["signal"])
        if label is None:
            raise ValueError(f"{source}, object {i}: unknown traffic signal")
        coords = convert_coordinates_to_yolo(item, width, height)
        lines.append(f"{label} {' '.join(map(str, coords))}\n")
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / (source.stem + ".txt")).write_text("".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()
    files = sorted(args.source.glob("*.json"))
    if not files or min(args.width, args.height) <= 0:
        parser.error("Provide JSON files and positive image dimensions")
    for path in files:
        create_yolo_label_file(path, args.output, args.width, args.height)
    print(f"Converted {len(files)} files")


if __name__ == "__main__":
    main()
