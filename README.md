**한국어** · [English](README.en.md)　 /　[전체 프로젝트](https://github.com/KIM-WAN-TAE?tab=repositories)　 /　[CI](https://github.com/KIM-WAN-TAE/traffic-light-vision/actions/workflows/checks.yml)

# 신호등 인식 | 주석 변환과 색상 판별

## 언제 사용하나요?

신호등 학습 데이터를 만들 때는 사람이 그린 사각형을 YOLO 형식으로 바꿔야 합니다. 모델이 신호등을 찾은 뒤에는 그 영역 안의 실제 색상도 검사할 수 있습니다.

> **예시** · 100 × 50 이미지에서 빨간불 박스의 두 꼭짓점이 (20, 10)과 (60, 30)이면 중심은 (40, 20), 크기는 40 × 20입니다. 이미지 크기로 나누면 학습용 한 줄은 `2 0.4 0.4 0.4 0.4`가 됩니다.

## 핵심 기능과 동작 원리

| 기능별 코드 | 처리 방식과 결과 |
| --- | --- |
| [라벨 변환](convert_labels.py#L44-L56) | 11개 신호 속성을 클래스 번호에 연결하고, 중심과 폭·높이를 0과 1 사이의 비율로 저장합니다. |
| [입력 검증](convert_labels.py#L26-L41) | 두 점을 거꾸로 그려도 순서를 바로잡습니다. 화면 밖이거나 면적이 0인 박스는 거부합니다. |
| [색상 판별](color_bgr2hsv_detect.py#L7-L29) | 검출 영역을 색상·채도·밝기인 HSV로 변환해 신호를 읽습니다. 빨강은 색상 범위 양끝을 모두 확인합니다. |

**주요 기여** · 좌표 변환과 색상 판별을 분리해 잘못된 라벨과 잘못된 검출을 각각 재현할 수 있게 했습니다.

[아키텍처](#system-architecture) · [빠른 실행](#빠른-실행)

## System architecture

**Which part finds the light, and which part reads its color?** The detector learns where to look from labeled boxes. At inference time, the color function examines pixels inside each box. Red and green together indicate a left turn. An empty crop returns “etc”.

[![Training labels and color inference](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

```mermaid
flowchart TB
    A(["Labeled image · JSON · Two corners, signal attributes and image size"])
    B["convert_labels.py · Check bounds and scale coordinates to 0–1"]
    C[("YOLO labels · class · cx · cy · w · h")]
    E["External training · Train a detector"]
    D(["BGR image · Top 300 rows · up to 1,980 px wide"])
    F["YOLO inference · conf = 0.2 · boxes in pixels"]
    G{"detect_traffic_light_color · Crop the box and convert BGR to HSV"}
    H(["Red and green · Left turn"])
    I(["Other matches · Stop, yellow or green"])
    J(["No usable color · etc"])
    classDef source fill:#f2f5f9,stroke:#728399,color:#2b435e,stroke-width:2px
    class A,C,D source
    classDef operation fill:#ebf4ff,stroke:#447bbc,color:#123f77,stroke-width:2px
    class B,E,F operation
    classDef decision fill:#fff5dc,stroke:#b7761a,color:#7a4505,stroke-width:2px
    class G,J decision
    classDef result fill:#e4f7f1,stroke:#238270,color:#085949,stroke-width:2px
    class H,I result
    classDef external stroke-dasharray:6 4
    class E external
    A -->|"x₁, y₁, x₂, y₂"| B
    B -->|"normalized xywh"| C
    C -.->|"training labels"| E
    D -->|"pixels"| F
    E -.->|"trained weights"| F
    F -->|"box position and size"| G
    G -->|"both colors"| H
    G -->|"color rule"| I
    G -->|"fallback"| J
```

</details>

<details>
<summary>Component interfaces and source files</summary>

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Label conversion](convert_labels.py) | Two corners and image dimensions | Sort coordinates, reject invalid boxes and normalize by width and height independently. |
| [Color rules](color_bgr2hsv_detect.py) | BGR crop restricted to a detection | Combine both red hue intervals. Red with green maps to the left-turn case. Empty crops return `etc`. |
| [Sample](examples/signals.json) | 100 by 50 pixels | A 40 by 20 box centered at pixel 40,20 yields four normalized values of 0.4. |

[`convert_labels.py`](convert_labels.py) · [`color_bgr2hsv_detect.py`](color_bgr2hsv_detect.py) · [`test_vision.py`](tests/test_vision.py)

</details>

## 빠른 실행

<details>
<summary>이 브랜치 내려받기</summary>

```bash
git clone --branch main --single-branch https://github.com/KIM-WAN-TAE/traffic-light-vision.git
cd traffic-light-vision
```

</details>

**Python 3.12** · 저장소 루트에서 실행합니다.

```bash
python3 convert_labels.py examples out --width 100 --height 50
cat out/signals.txt
```

기대값은 `2 0.4 0.4 0.4 0.4`입니다. 첫 값은 클래스, 나머지는 중심 x·y와 폭·높이 비율입니다.

### 실제 구동 조건과 순서

화면이 있는 별도 환경에 Ultralytics와 GUI 지원 OpenCV를 설치한 뒤 `python3 color_bgr2hsv_detect.py frame.jpg --weights best.pt`로 실제 영상 한 장을 검사합니다.

## 브랜치별 구현

- [`archive/opencv-dnn`](https://github.com/KIM-WAN-TAE/traffic-light-vision/tree/archive/opencv-dnn) · OpenCV DNN으로 YOLOv3 추론과 NMS 확인
- [`archive/yolo-tracking`](https://github.com/KIM-WAN-TAE/traffic-light-vision/tree/archive/yolo-tracking) · YOLOv8 검출 결과를 Deep SORT 추적 ID로 연결

[노트북 원본 변경 내역](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/2) · [객체 추적 원본 변경 내역](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/3)

## 샘플 한 건을 직접 변환하기

입력은 [100 × 50 예시](examples/signals.json)의 빨간 신호입니다. 두 점 `(20, 10)`, `(60, 30)`의 중심은 `(40, 20)`입니다. 출력은 `2 0.4 0.4 0.4 0.4`입니다.

모서리 순서가 바뀌면 정렬하고, 빈 박스·화면 밖 좌표·알 수 없는 클래스는 오류로 중단합니다. 입력 JSON과 이미지는 수정하지 않습니다.

## 검출 후 처리

[HSV 판별](color_bgr2hsv_detect.py)은 박스 안에서 적색의 양쪽 hue 구간, 황색, 녹색을 검사합니다. 실제 검출은 Ultralytics와 별도 가중치가 필요합니다. 픽셀 유무를 사용하는 규칙이라 조명 반사에 민감합니다. [ROS 실험](ros_nodes/)과 [다른 주석 형식](experiments/)은 별도로 보관했습니다. 신호 미션에서 사용하는 5개 클래스와 매핑이 다릅니다.

## 로컬 검증

```bash
python3 -m pip install numpy opencv-python-headless
python3 -m unittest discover -s tests -v
```
