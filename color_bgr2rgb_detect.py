from ultralytics import YOLO
import cv2
import time
import numpy as np

model = YOLO("best.pt")

# 이미지 파일 경로를 적절하게 변경하세요.
image_path = "/home/macaron/바탕화면/MORAI_V/20060816021880.jpg"
image = cv2.imread(image_path)
confidence_limit = 0.2

# ROI 좌표 (왼쪽 위와 오른쪽 아래)
roi_coordinates = ((0, 0), (1980, 300))


def detect_traffic_light_color(image, x, y, w, h):
    # Extract region of interest (ROI) from the image based on the rectangle
    roi = image[y:y+h, x:x+w]

    # Convert ROI to HSV color space
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Define HSV range for red color
    red_lower = np.array([0, 120, 70])
    red_upper = np.array([10, 255, 255])
    
    # Define HSV range for yellow color
    yellow_lower = np.array([20, 100, 100])
    yellow_upper = np.array([30, 255, 255])

    green_lower = np.array([45, 100, 100])
    green_upper = np.array([75, 255, 255])
    
    # Create binary masks for detecting red and yellow in the ROI
    red_mask = cv2.inRange(hsv, red_lower, red_upper)
    yellow_mask = cv2.inRange(hsv, yellow_lower, yellow_upper)
    # 초록색 범위에 해당하는 부분을 필터링합니다.
    green_mask = cv2.inRange(hsv, green_lower, green_upper)

    
    # Check which color is present based on the masks
    if cv2.countNonZero(red_mask) > 0:
        width = xmax - xmin
            height = ymax - ymin 
            margin = height//6
            quarter_width = width // 4
        if cv2.countNonZero(red_mask) > 0 and cv2.countNonZero(green_mask) > 0 :
            return 'turn left(red and green)'
        return 'stop'
    elif cv2.countNonZero(yellow_mask) > 0:
        return 'yellow'
    elif cv2.countNonZero(green_mask) > 0:
        return 'green'
    else: 
        return 'etc'


if image is not None:
    # ROI 적용
    roi_image = image[roi_coordinates[0][1]:roi_coordinates[1][1], roi_coordinates[0][0]:roi_coordinates[1][0]]
    model.to('cuda')
    t = time.time()
    # YOLO 모델을 사용하여 결과를 얻습니다.
    results = model(roi_image)
    s = time.time() - t
    print(s)
    # 예측된 객체의 바운딩 박스 정보를 출력합니다.
    boxes = results[0].boxes.cpu().numpy().data
    
    for box in boxes:
        label = results[0].names[int(box[5])]
        if box[4] > confidence_limit:
            left = int(box[0])
            bottom = int(box[1])
            right = int(box[2])
            top = int(box[3])
            
            # Determine the color of the detected traffic light
            color = detect_traffic_light_color(image, left, top, right-left, top-bottom)
            
            # Overlay the detected traffic light status on the main image
            font = cv2.FONT_HERSHEY_TRIPLEX
            font_scale = 1  
            font_thickness = 2  
            text_color = (0, 0, 255)  # Default color for text
            
            if color == 'red':
                message = "Detected Signal Status: Stop"
                
                text_color = (0, 0, 255)  # Red
            
            elif color == 'yellow':
                message = "Detected Signal Status: Slow Down"
                text_color = (0, 255, 255)  # Yellow
            
            elif color == 'turn left(red and green)':
                message = "Detected Signal Status: turn left"
                text_color = (0, 255, 255)  # Yellow
            
            else:
                message = "Detected Signal Status: {}".format(label)
                text_color = (0, 255, 0)  # Green
            print("{}".format(label))
            # Return the modified image and detected color
            cv2.putText(image, message, (15, 70), font, font_scale-0.5, text_color)
            cv2.putText(image, 34*'-', (10, 115), font, font_scale-0.5, (255,255,255))
            cv2.rectangle(image, (left, bottom), (right, top), (0, 255, 0), 2)
            # cv2.putText(image, f"{label}: {box[4]:.2f}", (left, bottom - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        else:
            pass

    # 결과 이미지 출력
    cv2.imshow("Results with Bounding Boxes", image)

    # 'q' 키를 눌러 창을 닫습니다.
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    print("이미지를 읽을 수 없습니다.")
