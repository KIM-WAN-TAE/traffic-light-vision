[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# OpenCV DNN · Reading YOLOv3 detections

This notebook traces the path from a network output array to image boxes. Each cell isolates an operation, from input scaling to duplicate suppression.

## System architecture

**Why do some YOLO boxes disappear?** A candidate needs both objectness and class probability above 0.9. OpenCV then compares the surviving boxes and suppresses overlaps using an intersection-over-union threshold of 0.5.

[![YOLOv3 output decoding](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["Darknet · yolov3.cfg · yolov3.weights"])
    B(["frame_2.jpg · OpenCV · BGR"])
    C["readNetFromDarknet · Load the detector and output layers"]
    D["blobFromImage · 416 × 416 · scale 1/255"]
    E["net.forward · Box center, size, objectness and class scores"]
    F{"Candidate filter · Are both scores above 0.9?"}
    G["Pixel coordinates · left · top · width · height"]
    H(["Discard candidate · Either score ≤ 0.9"])
    I(["NMSBoxes · Keep distinct detections · IoU 0.5"])
    classDef source fill:#f2f5f9,stroke:#728399,color:#2b435e,stroke-width:2px
    class A,B source
    classDef operation fill:#ebf4ff,stroke:#447bbc,color:#123f77,stroke-width:2px
    class C,D,E,G operation
    classDef decision fill:#fff5dc,stroke:#b7761a,color:#7a4505,stroke-width:2px
    class F,H decision
    classDef result fill:#e4f7f1,stroke:#238270,color:#085949,stroke-width:2px
    class I result
    A -->|"model"| C
    B -->|"resize"| D
    C -->|"detector"| E
    D -->|"input image"| E
    E -->|"detections"| F
    F -->|"pass"| G
    F -->|"reject"| H
    G -->|"boxes + scores"| I
```

</details>

### Component interfaces

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Notebook](practice2.ipynb) | Image, cfg and weights | Scale image values by 1/255 and create a 416 by 416 blob. |
| Candidate filter | Network outputs | The notebook reads objectness at index 4 and uses a threshold of 0.9. |
| Suppression | Boxes and scores | Inspect the NMS call with overlap threshold 0.5 before adapting it to a different detector. |

## What to inspect

Supply the external model files and frame_2.jpg. Count overlapping candidates before and after NMS on one image. The thresholds are experiment settings, not traffic-light accuracy measurements.

[Original tracking notes](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/cb27694c7bc58b99350f73846fab848a7a1c899b/README.md)
