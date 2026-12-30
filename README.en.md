[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# OpenCV DNN · Reading YOLOv3 detections

## When to use it

Use this notebook to see why YOLOv3 may report several boxes for one object and how duplicate detections are removed.

> **Example** · When two high-scoring boxes overlap heavily, keep the stronger one and suppress the redundant box. This is non-maximum suppression (NMS).

## How it works

| Source by feature | What the code does |
| --- | --- |
| [Prepare](practice2.ipynb) | Resize the image to 416 × 416 and divide pixel values by 255. |
| [Decode](practice2.ipynb) | Scale the model’s relative coordinates back to pixels in the original image. |
| [Suppress](practice2.ipynb) | Apply a score threshold of 0.9 and an overlap threshold of 0.5 in `NMSBoxes`. |

**My contribution** · This early notebook exposes intermediate values cell by cell. The thresholds are specific to this example.

[Architecture](#system-architecture) · [Quick start](#quick-start)

## System architecture

[한국어](README.md#시스템-아키텍처) · **English**

A detection survives only if **both objectness and the top class score exceed 0.9**. After conversion to image coordinates, non-maximum suppression uses an IoU threshold of 0.5 to reduce duplicate boxes.

[![OpenCV DNN · Filtering detections by score and overlap](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>How each step works</summary>

1. **Prepare the input** · Load the Darknet configuration and weights in OpenCV. Resize `frame_2.jpg` to 416 × 416 and divide pixel values by 255.
2. **Filter candidates** · The network returns box centers, sizes and two kinds of scores. Keep a candidate only when objectness and its best class score both exceed 0.9.
3. **Remove duplicates** · Convert centers and sizes to top-left coordinates, widths and heights in original pixels. `NMSBoxes` suppresses overlapping candidates at an IoU threshold of 0.5 and returns the boxes to display.

</details>

<details>
<summary>View detailed flow · Mermaid</summary>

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

<details>
<summary>Component interfaces and source files</summary>

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Notebook](practice2.ipynb) | Image, cfg and weights | Scale image values by 1/255 and create a 416 by 416 blob. |
| Candidate filter | Network outputs | The notebook reads objectness at index 4 and uses a threshold of 0.9. |
| Suppression | Boxes and scores | Inspect the NMS call with overlap threshold 0.5 before adapting it to a different detector. |

[`practice2.ipynb`](practice2.ipynb)

</details>

## Quick start

<details>
<summary>Get this branch</summary>

```bash
git clone --branch archive/opencv-dnn --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · From the repository root

```bash
python3 - <<'PY'
import json
from pathlib import Path
cells = json.loads(Path('practice2.ipynb').read_text())['cells']
for i, cell in enumerate(cells):
    if cell['cell_type'] == 'code':
        print(i, ''.join(cell['source']).strip().split('\n')[0])
PY
```

This lists code cell indices and their first lines without loading weights.

### Run the system

Install NumPy, OpenCV and Jupyter. Place `yolov3.cfg`, `yolov3.weights` and `yolov3.txt` under `darknet_model/`, with `frame_2.jpg` at the root. Run the cells in order using `jupyter notebook practice2.ipynb`.

## What to inspect

Supply the external model files and frame_2.jpg. Count overlapping candidates before and after NMS on one image. The thresholds are experiment settings, not traffic-light accuracy measurements.

[Original tracking notes](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/cb27694c7bc58b99350f73846fab848a7a1c899b/README.md)
