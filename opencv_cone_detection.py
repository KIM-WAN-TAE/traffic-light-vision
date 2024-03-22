#!/usr/bin/env python
# -- coding: utf-8 --
import rospy
import torch
import cv2
import numpy as np
import time
import os, sys
from std_msgs.msg import String
import numpy as np
from sensor_msgs.msg import CompressedImage
from cv_bridge import CvBridge, CvBridgeError
from TrafficLightDetector import TrafficLightDetector
# import torchvision.transforms as transforms
from matplotlib import pyplot as plt


class Cone_detection():

    def __init__(self):
        self.img_flag = True
        self.bridge = CvBridge()
        self.sub_img = rospy.Subscriber('/image_jpeg/compressed', CompressedImage, self.img_callback1, queue_size=1)
        self.sub_img2 = rospy.Subscriber('/image_jpeg/compressed2', CompressedImage, self.img_callback2, queue_size=1)
        self.obj_pub = rospy.Publisher('cone_obj', String, queue_size=1)
        self.img = None
        self.label = None
        self.cone = String()
        # # ROI 좌표 (왼쪽 위와 오른쪽 아래)
        # self.roi_coordinates = ((0, 0), (1980, 300))

         
    def img_callback1(self, img):

        if self.img_flag:
            self.img_flag = False
        try:
            # Convert Image to OpenCV Format (Compressed Image Message to CV2)
            self.img = self.bridge.compressed_imgmsg_to_cv2(img, "bgr8")         
        except CvBridgeError as e:
            print(e)

    
    def img_callback2(self, img):
        if self.img_flag:
            self.img_flag = False          
        try:
            # Convert Image to OpenCV Format (Compressed Image Message to CV2)
            self.img = self.bridge.compressed_imgmsg_to_cv2(img, "bgr8")         
        except CvBridgeError as e:
            print(e)
    

    def convert_filter(self):
        img_rgb = cv2.cvtColor(self.img, cv2.COLOR_BGR2RGB)
        img_HSV = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
        
        #오렌지 필터 정의
        img_thresh_low = cv2.inRange(img_HSV, np.array([100, 200, 200]), np.array([140, 255, 255])) 
        img_thresh_high = cv2.inRange(img_HSV, np.array([0, 50, 50]), np.array([15, 255, 255])) 
        img_thresh = cv2.bitwise_or(img_thresh_low, img_thresh_high) 
        kernel = np.ones((5, 5))
        img_thresh_opened = cv2.morphologyEx(img_thresh, cv2.MORPH_OPEN, kernel)
        img_thresh_blurred = cv2.medianBlur(img_thresh_opened, 5)
        return img_thresh_blurred
        
    def edge_filter(self):
        img_thresh_blurred = self.convert_filter()
        img_edges = cv2.Canny(img_thresh_blurred, 80, 160)
        _, contours, _ = cv2.findContours(np.array(img_edges), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        img_contours = np.zeros_like(img_edges)
       
        approx_contours = []
        for c in contours:
            approx = cv2.approxPolyDP(c, 10, closed = True)
            approx_contours.append(approx)
        
        all_convex_hulls = []   
        for ac in approx_contours:
            all_convex_hulls.append(cv2.convexHull(ac))
        img_all_convex_hulls = np.zeros_like(img_edges)
   
        convex_hulls_3to10 = []
        for ch in all_convex_hulls:
            if 3 <= len(ch) <= 10:
                convex_hulls_3to10.append(cv2.convexHull(ch))
        
        return convex_hulls_3to10
        # cv2.drawContours(img_convex_hulls_3to10, convex_hulls_3to10, -1, (255,255,255), 2)
        # plt.imshow(img_contours)
        # plt.show()

    def convex_hull_pointing_up(self, ch):
        points_above_center, points_below_center = [], []   
        x, y, w, h = cv2.boundingRect(ch)
        aspect_ratio = w / h 
        
        if aspect_ratio < 0.8:
            vertical_center = y + h / 2

            for point in ch:
                if point[0][1] < vertical_center:
                    points_above_center.append(point)
                elif point[0][1] >= vertical_center:
                    points_below_center.append(point)

            left_x = points_below_center[0][0][0] #: 만약 꼭지점이 세로 중심보다 아래에 위치한다면, points_below_center에 추가
            right_x = points_below_center[0][0][0] #  가장 오른쪽의 아래 꼭지점의 x좌표를 초기화
            for point in points_below_center: #  각각의 아래 꼭지점에 대해 반복하여 가장 왼쪽과 가장 오른쪽의 x좌표를 찾기기
                if point[0][0] < left_x:
                    left_x = point[0][0]
                if point[0][0] > right_x:
                    right_x = point[0][0]

            #  위쪽 꼭지점이 볼록 다각형의 "기둥" 범위 안에 있는지 확인,만약 기둥 범위를 벗어나면 False를 반환
            for point in points_above_center:
                if (point[0][0] < left_x) or (point[0][0] > right_x):
                    return False
        else:
            return False
            
        return True
    
    def detect(self):
        cones = []
        bounding_rects = []
        convex_hulls_3to10 = self.edge_filter()
        i=0
        
        for ch in convex_hulls_3to10:
            if self.convex_hull_pointing_up(ch):
                cones.append(ch)
                rect = cv2.boundingRect(ch)
                bounding_rects.append(rect)
        if cones is not None:
            img_res = self.img.copy()

            for rect in bounding_rects:
                cv2.rectangle(img_res, (rect[0], rect[1]), (rect[0]+rect[2], rect[1]+rect[3]), (1, 255, 1), 3)      
                cv2.imshow('frame',img_res)
                i += 1  # i를 1씩 증가시킴
                self.cone.data = "cone" + str(i)
                self.obj_pub.publish(self.cone)


        else:
            pass

def main():
    rospy.init_node("cone_detection")
    Ob = Cone_detection()
    start_rate = time.time() # 시간 스템프
    while not rospy.is_shutdown():
        diff = time.time() - start_rate
        #print("diff", diff)  
        start_rate = time.time()
        if not Ob.img_flag:
            Ob.detect()
        
        if cv2.waitKey(1) == ord('q'):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()