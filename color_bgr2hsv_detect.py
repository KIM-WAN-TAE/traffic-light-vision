"""Classify HSV colours within YOLO rectangles in the upper image region."""

import argparse
import cv2


def detect_traffic_light_color(image, x, y, w, h):
    height, width = image.shape[:2]
    left, top = max(0, x), max(0, y)
    right, bottom = min(x + w, width), min(y + h, height)
    if right <= left or bottom <= top:
        return "etc"
    hsv = cv2.cvtColor(image[top:bottom, left:right], cv2.COLOR_BGR2HSV)

    def present(low, high, saturation=100, value=100):
        return (
            cv2.countNonZero(
                cv2.inRange(hsv, (low, saturation, value), (high, 255, 255))
            )
            > 0
        )

    red = present(0, 10, 120, 70) or present(170, 179, 120, 70)
    green = present(45, 75)
    if red:
        return "turn left(red and green)" if green else "stop"
    if present(20, 30):
        return "yellow"
    return "green" if green else "etc"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--weights", default="best.pt")
    args = parser.parse_args()
    image = cv2.imread(args.image)
    if image is None:
        parser.error("Cannot read input image")
    from ultralytics import YOLO

    result = YOLO(args.weights)(image[:300, :1980], conf=0.2)[0]
    for box in result.boxes.xyxy.cpu().tolist():
        x1, y1, x2, y2 = map(int, box)
        color = detect_traffic_light_color(image, x1, y1, x2 - x1, y2 - y1)
        print(box, color)
        cv2.putText(
            image,
            color,
            (x1, max(16, y1 - 5)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
        )
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
    cv2.imshow("Traffic signals", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
