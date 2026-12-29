**한국어** · [English](README.en.md)　/　[프로젝트 개요](https://github.com/KIM-WAN-TAE/traffic-light-vision)

# OpenCV DNN · YOLOv3 검출 결과 해석

학습된 모델의 출력 배열이 이미지 위의 박스로 바뀌는 과정을 셀 단위로 살펴보는 초기 실험입니다. 입력 크기 변환과 중복 박스 제거를 분리해 확인할 수 있습니다.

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

## 코드에서 확인할 지점

외부 모델 파일과 frame_2.jpg가 필요합니다. 한 이미지에서 겹친 후보 수를 NMS 전후로 비교하세요. 이 노트북의 임계값은 실험 설정이며 신호등 검출 성능을 나타내지 않습니다.

[Original tracking notes](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/cb27694c7bc58b99350f73846fab848a7a1c899b/README.md)
