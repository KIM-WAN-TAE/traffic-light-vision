**한국어** · [English](README.en.md)　 /　[전체 프로젝트](https://github.com/KIM-WAN-TAE)　 /　[CI](https://github.com/KIM-WAN-TAE/traffic-light-vision/actions/workflows/checks.yml)

# 신호등 인식 | 주석 변환과 색상 판별

학습 데이터의 좌표 오류와 영상에서의 색상 판단을 따로 검사합니다. [변환기](convert_labels.py)는 신호 속성 11종을 클래스 ID로 바꾸고 두 모서리를 YOLO의 정규화된 중심점과 폭·높이로 변환합니다.

## 브랜치별 구현

- [`archive/opencv-dnn`](https://github.com/KIM-WAN-TAE/traffic-light-vision/tree/archive/opencv-dnn) · OpenCV DNN으로 YOLOv3 추론과 NMS 확인
- [`archive/yolo-tracking`](https://github.com/KIM-WAN-TAE/traffic-light-vision/tree/archive/yolo-tracking) · YOLOv8 검출 결과를 Deep SORT 추적 ID로 연결

[노트북 원본 변경 내역](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/2) · [객체 추적 원본 변경 내역](https://github.com/KIM-WAN-TAE/traffic-light-vision/pull/3)

## System architecture

The annotation converter and the color classifier run independently. A trained detector is an external dependency between those stages.

[![From traffic light labels to color decisions](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>Mermaid 다이어그램 펼치기</summary>

```mermaid
flowchart TD
A["JSON corners and signal attributes"] --> B["Check dimensions and class mapping"]
B --> C["Normalized YOLO labels"]
C -.-> D["External detector training"]
D -.-> E["Detector weights"]
F["BGR image"] --> G["YOLO boxes"]
E --> G
G --> H["Clip each region and convert to HSV"]
H --> I["Color rule or fallback"]
```

</details>

### Component interfaces

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Label conversion](convert_labels.py) | Two corners and image dimensions | Sort coordinates, reject invalid boxes and normalize by width and height independently. |
| [Color rules](color_bgr2hsv_detect.py) | BGR crop restricted to a detection | Combine both red hue intervals. Red with green maps to the left-turn case. Empty crops return `etc`. |
| [Sample](examples/signals.json) | 100 by 50 pixels | A 40 by 20 box centered at pixel 40,20 yields four normalized values of 0.4. |

## 샘플 한 건을 직접 변환하기

입력은 [100 × 50 예시](examples/signals.json)의 빨간 신호입니다. 두 점 `(20, 10)`, `(60, 30)`의 중심은 `(40, 20)`입니다. 출력은 `2 0.4 0.4 0.4 0.4`입니다.

```bash
python3 convert_labels.py examples out --width 100 --height 50
cat out/signals.txt
```

모서리 순서가 바뀌면 정렬하고, 빈 박스·화면 밖 좌표·알 수 없는 클래스는 오류로 중단합니다. 입력 JSON과 이미지는 수정하지 않습니다.

## 검출 후 처리

[HSV 판별](color_bgr2hsv_detect.py)은 박스 안에서 적색의 양쪽 hue 구간, 황색, 녹색을 검사합니다. 실제 검출은 Ultralytics와 별도 가중치가 필요합니다. 픽셀 유무를 사용하는 규칙이라 조명 반사에 민감합니다. [ROS 실험](ros_nodes/)과 [다른 주석 형식](experiments/)은 별도로 보관했습니다. 신호 미션에서 사용하는 5개 클래스와 매핑이 다릅니다.

## 로컬 검증

```bash
python3 -m pip install numpy opencv-python-headless
python3 -m unittest discover -s tests -v
```
