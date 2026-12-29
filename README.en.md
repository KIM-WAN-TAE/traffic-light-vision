[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# YOLOv8 and Deep SORT · Tracking across frames

This experiment follows an object across webcam frames. It converts detector corner coordinates to the origin and dimensions consumed by the tracker.

## System architecture

Deep SORT receives box extents and the original image. The display draws IDs only after track confirmation.

[![Per-frame detections and persistent tracks](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["VideoCapture(0) · 640 × 480 · BGR"])
    B[("yolov8n.pt · External weights")]
    C["YOLO.predict · xmin · ymin · xmax · ymax"]
    D{"confidence ≥ 0.6 · Filter each detection"}
    E["Box conversion · left · top · width · height"]
    F(["Skip box · No candidate for this box"])
    G["DeepSort.update_tracks · max_age = 50 · frame + detections"]
    H(["Confirmed tracks · track_id · to_ltrb()"])
    I(["Frame timing · FPS = 1 / Δt"])
    A -->|"frame"| C
    B -->|"weights"| C
    C -->|"boxes"| D
    D -->|"keep"| E
    D -->|"below threshold"| F
    E -->|"score · class · box"| G
    A -.->|" original frame"| G
    G -->|"is_confirmed()"| H
    G -->|"elapsed time"| I
```

</details>

### Component interfaces

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Detection](opencv.py) | Webcam index 0 and external weights | Keep boxes at confidence 0.6 or higher. |
| Tracking | Boxes, confidence, class and frame | Pass top-left coordinates and extents to Deep SORT with `max_age=50`. |
| Display | Confirmed tracks | Draw track IDs. Per-frame processing time is a local measurement, independent of tracking accuracy. |

## What to inspect

Provide a camera, weights and the class list. An unconfirmed track has no displayed ID even when a box is present. Inspect ID continuity after occlusion separately from displayed FPS.
