[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# YOLOv8 and Deep SORT · Tracking across frames

This experiment follows an object across webcam frames. It converts detector corner coordinates to the origin and dimensions consumed by the tracker.

## System architecture

The webcam script connects single-frame detections to a tracker. The notebook is a separate, earlier inference experiment.

[![Tracking objects across webcam frames](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TD
A["Webcam frame"] --> B["YOLOv8n"]
B --> C["Filter confidence at 0.6"]
C --> D["Convert corners to width and height"]
D --> E["Deep SORT"]
E --> F["Draw confirmed IDs and frame rate"]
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
