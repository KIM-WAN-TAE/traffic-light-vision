from ultralytics import YOLO
import cv2

model = YOLO("best.pt")

# 이미지 파일 경로를 적절하게 변경하세요.
image_path = "512_RD_1996_CF_002.jpg"
image = cv2.imread(image_path)
confidence_limit = 0.2

# ROI 좌표 (왼쪽 위와 오른쪽 아래)
roi_coordinates = ((0, 0), (1920, 500))

if image is not None:
    # ROI 적용
    roi_image = image[roi_coordinates[0][1]:roi_coordinates[1][1], roi_coordinates[0][0]:roi_coordinates[1][0]]

    # YOLO 모델을 사용하여 결과를 얻습니다.
    results = model(roi_image)

    # 예측된 객체의 바운딩 박스 정보를 출력합니다.
    boxes = results[0].boxes.cpu().numpy().data  # boxes는 x1, y1, x2, y2, confidence정보를 담고 있음
    for box in boxes:
        label = results[0].names[int(box[5])]
        if box[4] > confidence_limit:
            left = int(box[0])
            bottom = int(box[1])
            right = int(box[2])
            top = int(box[3])

            # ROI 좌표를 고려하여 바운딩 박스 좌표 조정
            left += roi_coordinates[0][0]
            bottom += roi_coordinates[0][1]
            right += roi_coordinates[0][0]
            top += roi_coordinates[0][1]

            cv2.rectangle(image, (left, bottom), (right, top), (0, 255, 0), 2)
            cv2.putText(image, f"{label}: {box[4]:.2f}", (left, bottom - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        else:
            pass

    # 결과 이미지 출력
    cv2.imshow("Results with Bounding Boxes", image)

    # 'q' 키를 눌러 창을 닫습니다.
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("이미지를 읽을 수 없습니다.")
