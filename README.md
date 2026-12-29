**한국어** · [English](README.en.md)　/　[프로젝트 개요](https://github.com/KIM-WAN-TAE/traffic-light-vision)

# OpenCV DNN · YOLOv3 검출 결과 해석

학습된 모델의 출력 배열이 이미지 위의 박스로 바뀌는 과정을 셀 단위로 살펴보는 초기 실험입니다. 입력 크기 변환과 중복 박스 제거를 분리해 확인할 수 있습니다.

## System architecture

The notebook demonstrates Darknet inference through OpenCV DNN. It expects separate configuration, weights and a test image.

[![From Darknet outputs to image boxes](docs/architecture/system.svg)](docs/architecture/system.svg)

<details>
<summary>Mermaid 다이어그램 펼치기</summary>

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

## 코드에서 확인할 지점

외부 모델 파일과 frame_2.jpg가 필요합니다. 한 이미지에서 겹친 후보 수를 NMS 전후로 비교하세요. 이 노트북의 임계값은 실험 설정이며 신호등 검출 성능을 나타내지 않습니다.

[Original tracking notes](https://github.com/KIM-WAN-TAE/traffic-light-vision/blob/cb27694c7bc58b99350f73846fab848a7a1c899b/README.md)
