[한국어](README.md) · **English**　/　[Project overview](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/main/README.en.md)

# OpenCV DNN · Reading YOLOv3 detections

This notebook traces the path from a network output array to image boxes. Each cell isolates an operation, from input scaling to duplicate suppression.

## System architecture

The notebook demonstrates Darknet inference through OpenCV DNN. It expects separate configuration, weights and a test image.

[![From Darknet outputs to image boxes](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TD
A["YOLOv3 configuration and weights"] --> B["OpenCV DNN"]
C["frame_2.jpg"] --> D["416 by 416 blob"]
D --> B
B --> E["Candidate boxes"]
E --> F["Objectness filter and NMS"]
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
