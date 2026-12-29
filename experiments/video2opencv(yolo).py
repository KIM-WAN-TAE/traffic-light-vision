import cv2
from ultralytics import YOLO
import time
CONFIDENCE_THRESHOLD = 0.45
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)

# 모델 초기화
model = YOLO('MORAI/cone_person/best.pt')


cap = cv2.VideoCapture('/home/wt/다운로드/23_18-06-38.avi')  # 동영상 파일 경로 지정
# 동영상 저장을 위한 설정
# output_file_path = '/home/wt/바탕화면/yolov8/'  # 저장할 동영상 파일 경로

fps = cap.get(cv2.CAP_PROP_FPS)  # 동영상의 프레임 속도
# 동영상 파일 불러오기
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))  # 프레임 너비
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))  # 프레임 높이
fourcc = cv2.VideoWriter_fourcc(*'XVID')  # 코덱 설정

out = cv2.VideoWriter('output1.avi', fourcc, fps, (frame_width, frame_height))
confidence_limit = 0.29
# t = time.time()
while True:
    ret, frame = cap.read()
    if not ret:
        break

    detection = model(source=[frame], save=False)[0]
    
    boxes = detection.boxes.cpu().numpy().data
    print(boxes)
    for box in boxes: 
        left = int(box[0])
        bottom = int(box[1])
        right = int(box[2])
        top = int(box[3])
        label = detection[0].names[int(box[5])]
    for data in detection.boxes.data.tolist():
        confidence = float(data[4])
        if box[4] > confidence_limit:
            cv2.putText(frame, label, (15, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.putText(frame, str(box[4]), (15, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.rectangle(frame, (left, bottom), (right, top), (0, 255, 0), 2)
        
    #cv2.imshow('frame',frame)
    out.write(frame)
    # 동영상에 프레임 쓰기
    
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
