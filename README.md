**한국어** · [English](README.en.md)　/　[프로젝트 개요](https://github.com/KIM-WAN-TAE/traffic-light-vision)

# YOLOv8과 Deep SORT · 프레임 사이의 객체 추적

## 언제 사용하나요?

웹캠 영상에서 같은 사람이 몇 프레임 동안 어디로 움직였는지 추적합니다. YOLOv8이 현재 프레임에서 물체를 찾고 Deep SORT가 이전 프레임의 물체와 연결합니다.

> **예시** · 검출 박스의 양 모서리가 (20, 10), (60, 30)이면 추적기에는 `[20, 10, 40, 20]`을 보냅니다. 뒤의 두 값은 오른쪽 아래 좌표가 아니라 폭과 높이입니다.

## 핵심 기능과 동작 원리

| 기능별 코드 | 처리 방식과 결과 |
| --- | --- |
| [검출 필터](opencv.py#L30-L36) | 신뢰도 0.6 미만인 후보를 제외합니다. |
| [좌표 변환](opencv.py#L38-L43) | 오른쪽 아래 좌표에서 왼쪽 위 좌표를 빼 폭과 높이를 얻습니다. |
| [추적 표시](opencv.py#L45-L57) | 이전 프레임의 기록과 연결해 트랙이 확정된 경우에만 화면에 ID를 표시합니다. |

**주요 기여** · 검출기와 추적기의 좌표 표현을 맞췄습니다. 첫 프레임에 ID가 없으면 트랙이 아직 확정되지 않았는지 먼저 확인하세요.

[아키텍처](#시스템-아키텍처) · [빠른 실행](#빠른-실행)

<a name="system-architecture"></a>

## 시스템 아키텍처

**한국어** · [English](README.en.md#system-architecture)

YOLOv8의 신뢰도가 **0.6 이상인 박스**만 Deep SORT에 전달합니다. 추적기가 이전 기록과 연결해 확정한 물체에만 ID를 표시하므로, 처음 검출된 프레임에서는 번호가 보이지 않을 수 있습니다.

[![YOLOv8 · 프레임 간 검출 연결과 ID 유지](docs/architecture/system.ko.svg)](docs/architecture/system.ko.svg)

<details>
<summary>단계별 동작 설명</summary>

1. **프레임별 검출** · 웹캠에서 프레임을 읽고 YOLOv8로 위치·신뢰도·클래스를 얻습니다. 신뢰도가 0.6보다 낮은 박스는 추적기에 보내지 않습니다.
2. **검출 연결** · 두 모서리 좌표를 왼쪽 위 좌표와 폭·높이로 바꿉니다. `update_tracks()`에 변환한 박스와 영상을 함께 넘기면 기존 기록과 비교해 추적 상태를 갱신합니다.
3. **화면 갱신** · 추적이 확정된 물체에만 박스와 ID를 그립니다. 한 프레임 처리 시간으로 FPS를 계산하고 다음 프레임을 읽습니다. 첫 검출에 ID가 바로 보이지 않을 수 있습니다.

</details>

<details>
<summary>세부 처리 흐름 보기 · Mermaid</summary>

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
    classDef source fill:#f2f5f9,stroke:#728399,color:#2b435e,stroke-width:2px
    class A,B source
    classDef operation fill:#ebf4ff,stroke:#447bbc,color:#123f77,stroke-width:2px
    class C,E,G operation
    classDef decision fill:#fff5dc,stroke:#b7761a,color:#7a4505,stroke-width:2px
    class D,F decision
    classDef result fill:#e4f7f1,stroke:#238270,color:#085949,stroke-width:2px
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
<summary>관련 소스와 인터페이스</summary>

| 구성 요소 | 입력 | 처리와 출력 |
| --- | --- | --- |
| [검출](opencv.py) | 웹캠 0번과 외부 가중치 | 신뢰도 0.6 이상인 박스를 남깁니다. |
| 추적 | 박스·점수·클래스·프레임 | 좌표를 변환한 뒤 `max_age=50`으로 설정한 Deep SORT에 전달합니다. |
| 표시 | 확정된 추적 결과 | ID와 FPS를 표시합니다. FPS는 추적 정확도와 별개입니다. |

[`opencv.py`](opencv.py)

</details>

## 빠른 실행

<details>
<summary>이 브랜치 내려받기</summary>

```bash
git clone --branch archive/yolo-tracking --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · 저장소 루트에서 실행합니다.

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

트래커의 `max_age=50`과 카메라 인덱스 0을 코드에서 직접 읽습니다.

### 실제 구동 조건과 순서

화면이 있는 환경에 `python3 -m pip install ultralytics deep-sort-realtime opencv-python`을 실행합니다. `yolov8_pretrained/`에 `yolov8n.pt`와 `coco128.txt`를 준비한 뒤 `python3 opencv.py`로 웹캠 영상을 엽니다.

## 코드에서 확인할 지점

카메라와 별도 가중치, 클래스 목록이 필요합니다. 검출 박스가 있어도 추적기가 확인하기 전까지는 ID가 표시되지 않습니다. 화면의 FPS와 가림 이후 ID가 유지되는지는 따로 평가해야 합니다.
