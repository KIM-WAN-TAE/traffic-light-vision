[한국어](README.md) · **English**　 /　[All projects](https://github.com/KIM-WAN-TAE/KIM-WAN-TAE/blob/main/README.en.md)　 /　[CI](https://github.com/KIM-WAN-TAE/traffic-light-vision/actions/workflows/checks.yml)

# Traffic light vision | Labels and color

The [converter](convert_labels.py) maps 11 signal attributes to class IDs and turns two rectangle corners into normalized YOLO center, width and height values. Annotation checks run independently of inference.

## Related branches

- [`archive/opencv-dnn`](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/archive/opencv-dnn/README.en.md) · YOLOv3 inference and NMS in OpenCV DNN
- [`archive/yolo-tracking`](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/archive/yolo-tracking/README.en.md) · YOLOv8 detections and Deep SORT track IDs

[Original notebook review](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/2) · [Original tracking review](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/3)

## System architecture

Normalized boxes train an external detector. During inference the detector locates the crop and HSV rules classify pixels inside it.

[![Training labels and color inference](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["Annotation JSON · Corners · attributes · image size"])
    B["convert_labels.py · Map class · validate bounds · normalize"]
    C[("YOLO labels · class · cx · cy · w · h")]
    E["External training · Train a detector"]
    D(["BGR image · Top 300 rows · up to 1,980 px wide"])
    F["YOLO inference · conf = 0.2 · boxes in pixels"]
    G{"detect_traffic_light_color · Clip ROI · BGR → HSV"}
    H(["Red + green · turn left"])
    I(["Other matches · stop · yellow · green"])
    J(["Empty or unmatched · etc"])
    A -->|"x₁, y₁, x₂, y₂"| B
    B -->|"normalized xywh"| C
    C -.->|"labels"| E
    D -->|"pixels"| F
    E -.->|"weights"| F
    F -->|"x, y, w, h"| G
    G -->|"both colors"| H
    G -->|"color rule"| I
    G -->|"fallback"| J
```

</details>

### Component interfaces

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Label conversion](convert_labels.py) | Two corners and image dimensions | Sort coordinates, reject invalid boxes and normalize by width and height independently. |
| [Color rules](color_bgr2hsv_detect.py) | BGR crop restricted to a detection | Combine both red hue intervals. Red with green maps to the left-turn case. Empty crops return `etc`. |
| [Sample](examples/signals.json) | 100 by 50 pixels | A 40 by 20 box centered at pixel 40,20 yields four normalized values of 0.4. |

## Work through one example

In the [100 × 50 example](examples/signals.json), the red box spans `(20, 10)` to `(60, 30)`. Its center is `(40, 20)`. The expected line is `2 0.4 0.4 0.4 0.4`.

```bash
python3 convert_labels.py examples out --width 100 --height 50
cat out/signals.txt
```

The converter reorders reversed corners and rejects empty boxes, coordinates outside the image and unknown classes. It leaves the input JSON and images untouched.

## Postprocessing

The [HSV classifier](color_bgr2hsv_detect.py) checks both red hue ranges, yellow and green within a detected box. End-to-end detection needs Ultralytics and trained weights. Pixel-presence rules are sensitive to glare. [ROS experiments](ros_nodes/) and [other input formats](experiments/) are separate. The five-class mission detector uses a different label map.

## Local checks

```bash
python3 -m pip install numpy opencv-python-headless
python3 -m unittest discover -s tests -v
```
