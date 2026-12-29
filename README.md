**한국어** · [English](README.en.md)　/　[프로젝트 개요](https://github.com/KIM-WAN-TAE/traffic-light-vision)

# YOLOv8과 Deep SORT · 프레임 사이의 객체 추적

같은 물체가 여러 프레임에 걸쳐 검출될 때 ID를 유지하는 실험입니다. 검출기가 내보낸 모서리 좌표를 추적기가 받는 시작점과 폭·높이로 바꿉니다.

## System architecture

**How does an object keep its ID across frames?** YOLO finds boxes independently in each frame. Deep SORT uses each box and the original image to update existing tracks. An object gets a visible ID only when its track is confirmed.

[![Per-frame detections and persistent tracks](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>View the Mermaid diagram</summary>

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

### Component interfaces

| Component | Input | Output and design decision |
| --- | --- | --- |
| [Detection](opencv.py) | Webcam index 0 and external weights | Keep boxes at confidence 0.6 or higher. |
| Tracking | Boxes, confidence, class and frame | Pass top-left coordinates and extents to Deep SORT with `max_age=50`. |
| Display | Confirmed tracks | Draw track IDs. Per-frame processing time is a local measurement, independent of tracking accuracy. |

## 코드에서 확인할 지점

카메라와 별도 가중치, 클래스 목록이 필요합니다. 검출 박스가 있어도 추적기가 확인하기 전까지는 ID가 표시되지 않습니다. 화면의 FPS와 가림 이후 ID가 유지되는지는 따로 평가해야 합니다.
