[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# YOLOv8 and Deep SORT · Tracking across frames

## When to use it

Track the same object across webcam frames. YOLOv8 locates objects in each image and Deep SORT matches them to earlier observations.

> **Example** · For corners (20, 10) and (60, 30), the tracker receives `[20, 10, 40, 20]`. The last two values are width and height.

## How it works

| Source by feature | What the code does |
| --- | --- |
| [Filter](opencv.py#L30-L36) | Discard detections with confidence below 0.6. |
| [Convert](opencv.py#L38-L43) | Subtract the top-left corner from the bottom-right corner to obtain width and height. |
| [Display](opencv.py#L45-L57) | Associate the detection with previous observations and display an ID only after confirmation. |

**My contribution** · I adapted detector coordinates for the tracker. A missing ID on the first frame may simply mean the track is still tentative.

[Architecture](#system-architecture) · [Quick start](#quick-start)

## System architecture

[한국어](README.md#시스템-아키텍처) · **English**

Only boxes with **confidence of at least 0.6** reach Deep SORT. The display shows IDs for confirmed tracks, so a new detection can appear before its ID does.

[![YOLOv8 · Associating detections across video frames](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>How each step works</summary>

1. **Detect each frame** · Read a webcam frame and obtain locations, scores and classes from YOLOv8. Discard boxes below 0.6 confidence before tracking.
2. **Associate detections** · Convert the two corners to left, top, width and height. Pass the boxes and image to `update_tracks()` to match them against existing tracks.
3. **Update the display** · Draw a box and ID only for confirmed tracks. Compute FPS from the frame duration and continue to the next frame. A first detection may have no visible ID yet.

</details>

<details>
<summary>View detailed flow · Mermaid</summary>

```mermaid
flowchart TB
    A(["Webcam · VideoCapture(0) · 640 × 480 · BGR"])
    B[("yolov8n.pt · External weights")]
    C["YOLO.predict · xmin · ymin · xmax · ymax"]
    D{"Confidence ≥ 0.6? · Check each box separately"}
    E["Convert box coordinates · Left, top, width and height"]
    F(["Skip this box · Below the confidence limit"])
    G["DeepSort.update_tracks · Match detections to tracks · max_age = 50"]
    H(["Confirmed tracks · Draw each ID and box"])
    I(["Frame timing · FPS = 1 / Δt"])
    classDef source fill:#f3f7fb,stroke:#96b9de,color:#18324e,stroke-width:2px
    class A,B source
    classDef operation fill:#e0eaf5,stroke:#709fd2,color:#18324e,stroke-width:2px
    class C,E,G operation
    classDef decision fill:#bdd3ea,stroke:#3c7bbe,color:#162d46,stroke-width:2px
    class D,F decision
    classDef result fill:#22466d,stroke:#22466d,color:#ffffff,stroke-width:2px
    class H,I result
    A -->|"frame"| C
    B -->|"weights"| C
    C -->|"boxes"| D
    D -->|"keep"| E
    D -->|"below threshold"| F
    E -->|"score · class · box"| G
    A -.->|"original frame"| G
    G -->|"is_confirmed()"| H
    G -->|"elapsed time"| I
```

</details>

<details>
<summary>Component interfaces and source files</summary>

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Detection](opencv.py) | Webcam index 0 and external weights | Keep boxes at confidence 0.6 or higher. |
| Tracking | Boxes, confidence, class and frame | Pass top-left coordinates and extents to Deep SORT with `max_age=50`. |
| Display | Confirmed tracks | Draw track IDs. Per-frame processing time is a local measurement, independent of tracking accuracy. |

[`opencv.py`](opencv.py)

</details>

## Quick start

<details>
<summary>Get this branch</summary>

```bash
git clone --branch archive/yolo-tracking --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · From the repository root

```bash
python3 - <<'PY'
import ast
from pathlib import Path
tree = ast.parse(Path('opencv.py').read_text())
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and ast.unparse(node.func) in ('DeepSort', 'cv2.VideoCapture'):
        print(ast.unparse(node))
PY
```

The source reports `max_age=50` and camera index 0 without opening a device.

### Run the system

On a desktop, run `python3 -m pip install ultralytics deep-sort-realtime opencv-python`. Supply `yolov8n.pt` and `coco128.txt` in `yolov8_pretrained/`, then run `python3 opencv.py` for webcam tracking.

## What to inspect

Provide a camera, weights and the class list. An unconfirmed track has no displayed ID even when a box is present. Inspect ID continuity after occlusion separately from displayed FPS.
