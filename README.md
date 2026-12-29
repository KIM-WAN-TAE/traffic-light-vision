**한국어** · [English](README.en.md)　/　[프로젝트 개요](https://github.com/KIM-WAN-TAE/traffic-light-vision)

# OpenCV DNN · YOLOv3 검출 결과 해석

## 언제 사용하나요?

YOLOv3가 한 물체 주위에 여러 개의 사각형을 그릴 때, 어떤 검출을 남기는지 한 장의 이미지로 확인하는 노트북입니다.

> **예시** · 같은 물체를 둘러싼 높은 점수의 박스 두 개가 크게 겹치면, 점수가 높은 박스를 먼저 남기고 다른 박스를 제거합니다. 이 절차를 비최대 억제(NMS)라고 합니다.

## 핵심 기능과 동작 원리

| 기능별 코드 | 처리 방식과 결과 |
| --- | --- |
| [입력 변환](practice2.ipynb) | 이미지를 416 × 416 크기로 바꾸고 픽셀 값을 255로 나눕니다. |
| [좌표 복원](practice2.ipynb) | 모델의 상대 좌표를 원본 이미지의 픽셀 좌표로 바꿉니다. |
| [중복 제거](practice2.ipynb) | `NMSBoxes`에 점수 기준 0.9와 겹침 기준 0.5를 적용합니다. |

**주요 기여** · 셀 단위로 중간값을 확인하는 초기 실험입니다. 두 임계값은 해당 예제의 설정입니다.

[아키텍처](#system-architecture) · [빠른 실행](#빠른-실행)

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

<details>
<summary>Component interfaces and source files</summary>

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Notebook](practice2.ipynb) | Image, cfg and weights | Scale image values by 1/255 and create a 416 by 416 blob. |
| Candidate filter | Network outputs | The notebook reads objectness at index 4 and uses a threshold of 0.9. |
| Suppression | Boxes and scores | Inspect the NMS call with overlap threshold 0.5 before adapting it to a different detector. |

[`practice2.ipynb`](practice2.ipynb)

</details>

## 빠른 실행

<details>
<summary>이 브랜치 내려받기</summary>

```bash
git clone --branch archive/opencv-dnn --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · 저장소 루트에서 실행합니다.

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

실행할 코드 셀의 번호와 첫 줄을 확인합니다. 모델 파일은 아직 열지 않습니다.

### 실제 구동 조건과 순서

NumPy, OpenCV, Jupyter를 설치하고 `darknet_model/` 아래에 `yolov3.cfg`, `yolov3.weights`, `yolov3.txt`를 둡니다. 루트에 `frame_2.jpg`를 넣고 `jupyter notebook practice2.ipynb`에서 셀을 순서대로 실행합니다.

## 코드에서 확인할 지점

외부 모델 파일과 frame_2.jpg가 필요합니다. 한 이미지에서 겹친 후보 수를 NMS 전후로 비교하세요. 이 노트북의 임계값은 실험 설정이며 신호등 검출 성능을 나타내지 않습니다.

[Original tracking notes](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/cb27694c7bc58b99350f73846fab848a7a1c899b/README.md)
