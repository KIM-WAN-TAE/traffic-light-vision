[한국어](README.md) · **English**　 /　[All projects](https://github.com/KIM-WAN-TAE?tab=repositories)　 /　[CI](https://github.com/KIM-WAN-TAE/traffic-light-vision/actions/workflows/checks.yml)

# Traffic light vision | Labels and color

## When to use it

Use the converter to turn hand-drawn traffic light rectangles into YOLO labels. After a detector locates a signal, a separate color check can inspect the pixels inside the box.

> **Example** · In a 100 × 50 image, a red signal from (20, 10) to (60, 30) has center (40, 20) and size 40 × 20. Dividing by image dimensions gives the YOLO row `2 0.4 0.4 0.4 0.4`.

## How it works

| Source by feature | What the code does |
| --- | --- |
| [Convert](convert_labels.py#L44-L56) | Map 11 signal attributes to class IDs and normalize the center, width and height. |
| [Validate](convert_labels.py#L26-L41) | Reorder reversed corners and reject zero-area or out-of-frame boxes. |
| [Classify](color_bgr2hsv_detect.py#L7-L29) | Convert the crop to hue, saturation and value (HSV). Test both ends of the hue scale for red. |

**My contribution** · I separated annotation conversion from color classification so a label error can be reproduced independently of a detection error.

[Architecture](#system-architecture) · [Quick start](#quick-start)

## System architecture

[한국어](README.md#시스템-아키텍처) · **English**

YOLO uses weights trained externally on the converted labels to locate each light. The HSV test examines **only pixels inside that box**. Testing red and green together first prevents a left-turn signal from being classified as a stop.

[![Traffic lights · YOLO localization and HSV signal classification](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>How each step works</summary>

1. **Prepare training labels** · Sort the two JSON corners and reject empty or out-of-bounds boxes. Map the signal attribute to a class ID and normalize center and size by image dimensions for YOLO.
2. **Locate the signal** · Load externally trained weights. Run detection at confidence 0.2 over the top 300 rows and up to 1,980 columns, then crop each box from the original image.
3. **Read the color** · Convert the crop to HSV and test both ends of the red hue range. Red with green means a left turn and red alone means stop. Otherwise check yellow, then green. Empty or unmatched crops yield `etc`.

</details>

<details>
<summary>View detailed flow · Mermaid</summary>

```mermaid
flowchart TB
    A(["Labeled image · JSON · Two corners, signal attributes and image size"])
    B["convert_labels.py · Check bounds and scale coordinates to 0–1"]
    C[("YOLO labels · class · cx · cy · w · h")]
    E["External training · Train a detector"]
    D(["BGR image · Top 300 rows · up to 1,980 px wide"])
    F["YOLO inference · conf = 0.2 · boxes in pixels"]
    G{"detect_traffic_light_color · Crop the box and convert BGR to HSV"}
    H(["Red and green · Left turn"])
    I(["Other matches · Stop, yellow or green"])
    J(["No usable color · etc"])
    classDef source fill:#f2f5f9,stroke:#728399,color:#2b435e,stroke-width:2px
    class A,C,D source
    classDef operation fill:#ebf4ff,stroke:#447bbc,color:#123f77,stroke-width:2px
    class B,E,F operation
    classDef decision fill:#fff5dc,stroke:#b7761a,color:#7a4505,stroke-width:2px
    class G,J decision
    classDef result fill:#e4f7f1,stroke:#238270,color:#085949,stroke-width:2px
    class H,I result
    classDef external stroke-dasharray:6 4
    class E external
    A -->|"x₁, y₁, x₂, y₂"| B
    B -->|"normalized xywh"| C
    C -.->|"training labels"| E
    D -->|"pixels"| F
    E -.->|"trained weights"| F
    F -->|"box position and size"| G
    G -->|"both colors"| H
    G -->|"color rule"| I
    G -->|"fallback"| J
```

</details>

<details>
<summary>Component interfaces and source files</summary>

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Label conversion](convert_labels.py) | Two corners and image dimensions | Sort coordinates, reject invalid boxes and normalize by width and height independently. |
| [Color rules](color_bgr2hsv_detect.py) | BGR crop restricted to a detection | Combine both red hue intervals. Red with green maps to the left-turn case. Empty crops return `etc`. |
| [Sample](examples/signals.json) | 100 by 50 pixels | A 40 by 20 box centered at pixel 40,20 yields four normalized values of 0.4. |

[`convert_labels.py`](convert_labels.py) · [`color_bgr2hsv_detect.py`](color_bgr2hsv_detect.py) · [`test_vision.py`](tests/test_vision.py)

</details>

## Quick start

<details>
<summary>Get this branch</summary>

```bash
git clone --branch main --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · From the repository root

```bash
python3 convert_labels.py examples out --width 100 --height 50
cat out/signals.txt
```

Expect `2 0.4 0.4 0.4 0.4`. The class is followed by normalized center x, center y, width and height.

### Run the full workflow

In a separate desktop environment with Ultralytics and GUI-enabled OpenCV, run `python3 color_bgr2hsv_detect.py frame.jpg --weights best.pt` on a real frame.

## Related branches

- [`archive/opencv-dnn`](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/archive/opencv-dnn/README.en.md) · YOLOv3 inference and NMS in OpenCV DNN
- [`archive/yolo-tracking`](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/archive/yolo-tracking/README.en.md) · YOLOv8 detections and Deep SORT track IDs

[Original notebook review](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/2) · [Original tracking review](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/3)

## Work through one example

In the [100 × 50 example](examples/signals.json), the red box spans `(20, 10)` to `(60, 30)`. Its center is `(40, 20)`. The expected line is `2 0.4 0.4 0.4 0.4`.

The converter reorders reversed corners and rejects empty boxes, coordinates outside the image and unknown classes. It leaves the input JSON and images untouched.

## Postprocessing

The [HSV classifier](color_bgr2hsv_detect.py) checks both red hue ranges, yellow and green within a detected box. End-to-end detection needs Ultralytics and trained weights. Pixel-presence rules are sensitive to glare. [ROS experiments](ros_nodes/) and [other input formats](experiments/) are separate. The five-class mission detector uses a different label map.

## Local checks

```bash
python3 -m pip install numpy opencv-python-headless
python3 -m unittest discover -s tests -v
```
