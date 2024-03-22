#!/usr/bin/env python
# -- coding: utf-8 --
import rospy
import torch
import cv2
import numpy as np
import time
import os, sys
from macaron_6_svac.msg import Traffic, obj_info
from morai_msgs.msg import GPSMessage

from sensor_msgs.msg import CompressedImage
from cv_bridge import CvBridge, CvBridgeError
from ultralytics import YOLO
from TrafficLightDetector import TrafficLightDetector
class Object_detection():

    def __init__(self):
        self.img_flag = True
        self.bridge = CvBridge()
        self.sub_img = rospy.Subscriber('/image_jpeg/compressed', CompressedImage, self.img_callback1, queue_size=1)
        self.sub_img2 = rospy.Subscriber('/image_jpeg/compressed2', CompressedImage, self.img_callback2, queue_size=1)
        self.obj_pub = rospy.Publisher('traffic_obj', Traffic, queue_size=1)
        self.velocit_pub = rospy.Publisher('obj_info',obj_info,queue_size=1)
        # ROI 좌표 (왼쪽 위와 오른쪽 아래)
        self.roi_coordinates = ((0, 0), (1980, 300))
        self.img = None
        self.confidence_limit = 0.6
        self.label = None

        #학습된 weight 경로
        # self.WEIGHT_PATH = (os.path.dirname(os.path.abspath(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))))+"/pt/moraiTest.pt"
        #self.WEIGHT_PATH = (os.path.dirname(os.path.abspath(os.path.dirname(os.path.abspath(os.path.dirname(__file__))))))+"/pt/b30_s50.pt"

        self.model = YOLO("/home/macaron/catkin_ws/src/macaron_6_svac/pt/best_traffic.pt")

        self.record = False
        self.out = None
    


    def img_callback1(self, img):

        if self.img_flag:
            self.img_flag = False
            
        now_time = img.header.stamp.secs+img.header.stamp.nsecs/1000000000
        real_time = time.time()

        try:
            # Convert Image to OpenCV Format (Compressed Image Message to CV2)
            self.img = self.bridge.compressed_imgmsg_to_cv2(img, "bgr8")
            self.img = img
            
        except CvBridgeError as e:
            print(e)

    
    def img_callback2(self, img):

        if self.img_flag:
            self.img_flag = False
            
        now_time = img.header.stamp.secs+img.header.stamp.nsecs/1000000000
        real_time = time.time()

        try:
            # Convert Image to OpenCV Format (Compressed Image Message to CV2)
            self.img = self.bridge.compressed_imgmsg_to_cv2(img, "bgr8")
            self.img = img
            
        except CvBridgeError as e:
            print(e)


    def img_process(self, img):
        
        a = 1.2
        print("img.shape",img.shape)
        h,w,_ = img.shape
        img = img[int((w-(1/a)*w)/2):w-int((w-(1/a)*w)/2), int((h-(1/a)*h)/2):h-int((h-(1/a)*h)/2)]
        img = cv2.resize(img, (640,480))
        return img
    
    def bounding_box(self):
            img = self.img
            # ROI 적용
            #roi_image = img[self.roi_coordinates[0][1]:self.roi_coordinates[1][1], self.roi_coordinates[0][0]:self.roi_coordinates[1][0]]
            self.model.to('cuda')
            #t = time.time()
            # YOLO 모델을 사용하여 결과를 얻습니다.
            #results = self.model(roi_image)
            results = self.model(img)
            #s = time.time() - t
            #print(s)
            # 예측된 객체의 바운딩 박스 정보를 출력합니다.
            boxes = results[0].boxes.cpu().numpy().data

            
            for box in boxes: 
                left = int(box[0])
                bottom = int(box[1])
                right = int(box[2])
                top = int(box[3])
                label = results[0].names[int(box[5])]
                self.label = label
                if box[4] < self.confidence_limit:
                    # Determine the color of the detected traffic light
                    color = TrafficLightDetector(self.img, left, top, right-left, top-bottom)                    
                    # Overlay the detected traffic light status on the main image
                    font = cv2.FONT_HERSHEY_TRpassIPLEX
                    font_scale = 1  
                    font_thickness = 2  
                    text_color = (0, 0, 255)  # Default color for text
                    
                    if color == 'red':
                        label = 'red'                  
                        text_color = (0, 0, 255)  # Red
                    
                    elif color == 'yellow':
                        label = 'yellow'
                        text_color = (0, 255, 255)   # Yellow
                    
                    elif color == 'red and green':
                        label = 'yellow'
                        text_color = (0, 255, 255)  # 
                    else:
                        color == 'None'
                        label = self.label
                        #message = "Detected Signal Status: {}".format(label)
                        text_color = (0, 255, 0)  # Green
                    print("{}".format(label))
                # Return the modified image and detected color
                cv2.putText(img, label, (15, 70), font, font_scale-0.5, text_color)
                cv2.putText(img, 34*'-', (10, 115), font, font_scale-0.5, (255,255,255))
                cv2.rectangle(img, (left, bottom), (right, top), (0, 255, 0), 2)
                print(label)          
                obj_msg = label
                self.obj_pub.publish(obj_msg)
                # cv2.putText(image, f"{label}: {box[4]:.2f}", (left, bottom - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                pass

    #     # 결과 이미지 출력
    #     cv2.imshow("Results with Bounding Boxes", self.img)

    #     # 'q' 키를 눌러 창을 닫습니다.
    #     cv2.waitKey(0)
    #     cv2.destroyAllWindows()
    # else:
    #     print("이미지를 읽을 수 없습니다.")
    # def yolo_detection(self, mode=1):

    #     if mode == 1:
    #         img = self.img1 
    #     elif mode == 2:
    #         img = self.img2 
        
    #     obj_msg = Traffic()
        
    #     img = self.img_process(img)     

    #     results = self.model([img], size=416) 

    #     #object_detection결과가 bbox에 담긴다
    #     bbox = results.xyxy[0]
    #     # bbox2 = results2.xyxy[0]

    #     #인지된 객제가 있디면
    #     if len(bbox) > 0:
    #         #print("----------------------------------------")
    #         #print('obj_num:{}'.format(len(bbox)))
    #         for i in bbox: # 순서대로 [ xmin | ymin | xmax | ymax | conf | cls ]
    #             if i[4] > 0.55:
    #                 detected_obj = obj_info()
    #                 left = int(i[0])
    #                 bottom = int(i[1])
    #                 right = int(i[2])
    #                 top = int(i[3])
    #                 label = str(results.names[int(i[5])])
    #                 # print(label)
    #                 # print(type(label))
    #                 prob = i[4]
    #                 #메시지에 xmin, xmax, ymin, ymax, cls_name을 입력해준다.
    #                 detected_obj.xmin = left
    #                 detected_obj.ymin = bottom
    #                 detected_obj.xmax = right
    #                 detected_obj.ymax = top
    #                 detected_obj.ns = label
    #                 obj_msg.obj.append(detected_obj)
    #                 # 인지된 객체 바운딩박스 그려준다.
    #                 cv2.rectangle(img, (left, top), (right, bottom), (255,0,0), 3 ) 
    #                 cv2.putText(img, "{} [{:.2f}]".format(label, float(prob)),
    #                 (left, top - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
    #                 (0,0,255), 2)
            #print("----------------------------------------")
            #처리가 끝나면 메시지 publish





def main():
    rospy.init_node("object_detection")
    Ob = Object_detection()
    start_rate = time.time() # 시간 스템프

    while not rospy.is_shutdown():
        diff = time.time() - start_rate
        print("diff",diff)

        print(Ob.obj_pub)
        
        start_rate = time.time()
        print(Ob.img_flag)
        if not Ob.img_flag:
            Ob.bounding_box()
            # Ob.yolo_detection(2)
        
        if cv2.waitKey(1) == ord('q'):
            break

    # Ob.out.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
