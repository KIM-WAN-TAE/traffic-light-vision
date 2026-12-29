#!/usr/bin/env python
# -- coding: utf-8 --
import rospy
import torch
import cv2
import numpy as np
import time
import os, sys
from std_msgs.msg import String
from macaron_6_svac.msg import Traffic, obj_info
from morai_msgs.msg import GPSMessage
import numpy as np
from sensor_msgs.msg import CompressedImage
from cv_bridge import CvBridge, CvBridgeError
from ultralytics import YOLO
from TrafficLightDetector import TrafficLightDetector
import torchvision.transforms as transforms
class Object_detection():

    def __init__(self):
        self.img_flag = True
        self.bridge = CvBridge()
        self.sub_img = rospy.Subscriber('/image_jpeg/compressed', CompressedImage, self.img_callback1, queue_size=1)
        self.sub_img2 = rospy.Subscriber('/image_jpeg/compressed2', CompressedImage, self.img_callback2, queue_size=1)
        self.obj_pub = rospy.Publisher('traffic_obj', String, queue_size=1)
        self.velocit_pub = rospy.Publisher('obj_info', obj_info, queue_size=1)
        # ROI 좌표 (왼쪽 위와 오른쪽 아래)
        self.roi_coordinates = ((0, 0), (1980, 300))
        self.img = None
        self.confidence_limit = 1
        self.label = None
        self.traffic = String()

        # 학습된 weight 경로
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
            # print("Img Load Success")
            
            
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
           
            
        except CvBridgeError as e:
            print(e)


    def img_process(self, img):
        a = 1.2
        h, w, _ = img.shape
        img = img[int((w-(1/a)*w)/2):w-int((w-(1/a)*w)/2), int((h-(1/a)*h)/2):h-int((h-(1/a)*h)/2)]
        img = cv2.resize(img, (640,480))
        return img

    def bounding_box(self):
        img = self.img
        img1 = img.copy()
        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2RGB)
        img1 = img1.astype(np.float32)
        img1 /=255.0
        img1 = torch.tensor(img1).permute(2,0,1)
        img1 = torch.unsqueeze(img1, dim = 0)
        print(img1)

        self.model.to('cuda')
        results = self.model(img1)
        print(1, results)
        boxes = results[0].boxes.cpu().numpy().data
      
        print("이미지의 데이터 타입:", img1.dtype)


        for box in boxes: 
            left = int(box[0])
            bottom = int(box[1])
            right = int(box[2])
            top = int(box[3])
            label = results[0].names[int(box[5])]
            self.label = label
            print(label)
            if box[4] < self.confidence_limit:
                color = TrafficLightDetector(self, self.img, left, top, right-left, top-bottom)
                print(color) 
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
                    text_color = (0, 255, 0)  # Green
                    

            cv2.putText(img, label, (15, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.rectangle(img, (left, bottom), (right, top), (0, 255, 0), 2)
            cv2.imshow("detect_image",img)
            print(label)
            self.traffic.data = label
            self.obj_pub.publish(self.traffic)

def main():
    rospy.init_node("object_detection")
    Ob = Object_detection()
    start_rate = time.time() # 시간 스템프

    while not rospy.is_shutdown():
        diff = time.time() - start_rate
        #print("diff", diff)
        
        start_rate = time.time()

        if not Ob.img_flag:
            Ob.bounding_box()
        
        if cv2.waitKey(1) == ord('q'):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()

    # def img_callback1(self, img):

    #     if self.img_flag:
    #         self.img_flag = False
    #         img = np.fromstring(img.data, np.uint8,source="/home/macaron/anaconda3/envs/yolov8/lib/python3.9/site-packages/ultralytics/assets") 
    #         print(img)
    #     else:
    #         pass
            
       

    
    # def img_callback2(self, img):

    #     if self.img_flag:
    #         self.img_flag = False
    #         img = np.fromstring(img.data, np.uint8,source="/home/macaron/anaconda3/envs/yolov8/lib/python3.9/site-packages/ultralytics/assets") 
    #     else:
    #         pass
       

    # def img_callback1(self, img):
    #     if self.img_flag:
    #         self.img_flag = False
    #         #img = np.frombuffer(img.data, dtype=np.uint8).reshape(640, 480, -1)
    #         #img = np.frombuffer(img.data, dtype=np.uint8)
    #         img = np.array(img.data,dtype=np.uint8)
    #     else:
    #         pass


    # def img_callback2(self, img):
    #     if self.img_flag:
    #         self.img_flag = False
    #         img = np.array(img.data,dtype=np.uint8)
    #         #img = np.frombuffer(img.data, dtype=np.uint8).reshape(640, 480, -1)
            
    #     else:
    #         pass
