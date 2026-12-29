[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# OpenCV DNN · Reading YOLOv3 detections

This notebook traces the path from a network output array to image boxes. Each cell isolates an operation, from input scaling to duplicate suppression.

## System architecture

The notebook tests objectness and the best class probability separately. It then maps normalized coordinates back to the input image for suppression.

[![YOLOv3 output decoding](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["Darknet · yolov3.cfg · yolov3.weights"])
    B(["frame_2.jpg · OpenCV · BGR"])
    C["readNetFromDarknet · Output layer names"]
    D["blobFromImage · 416 × 416 · scale 1/255"]
    E["net.forward · cx · cy · w · h · objectness · classes"]
    F{"Candidate filter · p[4] &gt; 0.9  ∧  max(p[5:]) &gt; 0.9"}
    G["Pixel coordinates · left · top · width · height"]
    H(["Discard candidate · Either score ≤ 0.9"])
    I(["NMSBoxes · score &gt; 0.9 · IoU 0.5"])
    A -->|"model"| C
    B -->|"resize"| D
    C -->|"outputs"| E
    D -->|"setInput"| E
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
