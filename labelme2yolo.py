import os
import sys
import argparse
import shutil
import math
from collections import OrderedDict

import json
import cv2
import PIL.Image
  
from sklearn.model_selection import train_test_split
from labelme import utils


class Labelme2YOLO(object):
    
    def __init__(self, json_dir, to_seg=False):
        #json 디렉토리 변수 설정
        self._json_dir = json_dir
        # label id 변수 설정
        self._label_id_map = self._get_label_id_map(self._json_dir)
        i = 'YOLODataset'
        # 현재 json이 있는 디렉토리에 YoloDataset 폴더 추가
        self._save_path_pfx = os.path.join(self._json_dir, i)
        self.keys_list = self.extract_keys_to_list(self._label_id_map )
        self.values_list = self.extract_values_to_list(self._label_id_map)

    def _make_train_val_dir(self):
        # 현재 YoloDataset 폴더가 있는 디렉토리에 labels,images 폴더 추가
        self._label_dir_path = os.path.join(self._save_path_pfx, 'labels/')
        self._image_dir_path = os.path.join(self._save_path_pfx, 'images/')
        # 현재 labels,images 있는 디렉토리에 train, val 추가
        for yolo_path in (os.path.join(self._label_dir_path + 'train/'),
                          os.path.join(self._label_dir_path + 'val/'),
                          os.path.join(self._image_dir_path + 'train/'), 
                          os.path.join(self._image_dir_path + 'val/')):
            
            if os.path.exists(yolo_path):
                # yolo path가 존재하면 지정된 디렉토리와 그 하위 디렉토리 및 파일을 모두 삭제할 
                shutil.rmtree(yolo_path)
            # yolo path에 해당하는 폴더 생성
            os.makedirs(yolo_path)    
                
    def _get_label_id_map(self, json_dir):
        label_set = set()
        signal_dict = {
            'red_cone': 0,
            'person': 1
        }

        return signal_dict 
    def extract_keys_to_list(self, dictionary):
        keys_list = list(dictionary.keys())
        return keys_list

    def extract_values_to_list(self, dictionary):
        values_list = list(dictionary.values())
        return values_list

        
        
    def _train_test_split(self, folders, json_names, val_size):
        
        # folders 리스트의 길이가 0보다 큰지 확인,'train'이 folders에 포함되어 있는지 확인,val'이 folders에 포함되어 있는지 확인
        if len(folders) > 0 and 'train' in folders and 'val' in folders:
            train_folder = os.path.join(self._json_dir, 'train/')
            # train_json_names 리스트에는 'train/' 디렉토리에 있는 실제 파일들의 이름에 '.json'이 붙은 목록이 저장됨
            train_json_names = [train_sample_name + '.json' \
                                for train_sample_name in os.listdir(train_folder) \
                                if os.path.isdir(os.path.join(train_folder, train_sample_name))]
            
            # val_json_names 리스트에는 'val/' 디렉토리에 있는 실제 파일들의 이름에 '.json'이 붙은 목록이 저장됨
            val_folder = os.path.join(self._json_dir, 'val/')
            val_json_names = [val_sample_name + '.json' \
                              for val_sample_name in os.listdir(val_folder) \
                              if os.path.isdir(os.path.join(val_folder, val_sample_name))]
            
            return train_json_names, val_json_names
        
        train_idxs, val_idxs = train_test_split(range(len(json_names)), 
                                                test_size=val_size)
        # train data 검증 데이터 분할
        train_json_names = [json_names[train_idx] for train_idx in train_idxs]
        val_json_names = [json_names[val_idx] for val_idx in val_idxs]
        
        return train_json_names, val_json_names


    
    def convert(self, val_size):
        #os.listdir(self._json_dir): self._json_dir 디렉토리에 있는 모든 파일과 하위 디렉토리의 이름을 리스트로 반환
        #os.path.isfile(os.path.join(self._json_dir, file_name)): 각 파일에 대해 해당 경로가 실제 파일인지 확인
        #file_name.endswith('.json'): 파일 이름이 '.json'으로 끝나는지 확인
        self._make_train_val_dir()
        
        json_names = [file_name for file_name in os.listdir(self._json_dir) \
                      if os.path.isfile(os.path.join(self._json_dir, file_name)) and \
                      file_name.endswith('.json')]
        # print(json_names)
        # file_name == folder_name
        folders =  [file_name for file_name in os.listdir(self._json_dir) \
                    if os.path.isdir(os.path.join(self._json_dir, file_name))]
        train_json_names, val_json_names = self._train_test_split(folders, json_names, val_size)
        
        # convert labelme object to yolo format object, and save them to files
        # # also get image from labelme json file and save them under images folder
        # # 'train/'에 대한 작업을 train_json_names에 대해 수행한 후, 'val/'에 대한 작업을 val_json_names에 대해 수행
        for target_dir, json_names in zip(('train/', 'val/'), 
                                          (train_json_names, val_json_names)):
            for json_name in json_names:
                json_path = os.path.join(self._json_dir, json_name)
                json_data = json.load(open(json_path))
                # labelme 형식으로 변환
                # output_data = {"shapes": []}
                # for obj in json_data.get("objects", []):
                #     shape = {
                #         "label": obj["attribute"]["signal"],
                #         "class_name": obj["class_name"],
                #         "line_color": None,
                #         "fill_color": None,
                #         "points": obj["data"],
                #         "shape_type": "rectangle",
                #         "flags": {},
                #     }
                #     output_data["shapes"].append(shape)
                #     # print(output_data)


                # json_data = output_data              
                # print('Converting %s for %s ...' % (json_name, target_dir.replace('/', '')))
                
                # 이미지 train/ val/로 각각 분할하기
                img_path = self._save_yolo_image(json_name, self._image_dir_path, target_dir)
                if img_path is not None:             
                    yolo_obj_list = self._get_yolo_object_list(json_data, img_path)
                    print(yolo_obj_list)

                    if yolo_obj_list is not None:
                        self._save_yolo_label(json_name, 
                                            self._label_dir_path, 
                                            target_dir, 
                                            yolo_obj_list)
                    else:
                        os.remove(json_path)
                        os.remove(img_path)
                else:
                    # os.remove(json_path)
                    continue
        
        print('Generating dataset.yaml file ...')
        self._save_dataset_yaml()
    
    def _get_yolo_object_list(self, json_data, img_path):
        yolo_obj_list = []
        img_h, img_w, _ = cv2.imread(img_path).shape
        for shape in json_data['shapes']:
            if shape['shape_type'] == 'rectangle':
                yolo_obj = self._rectangle_shape_yolo_object(shape, img_h, img_w)
                if yolo_obj is not None:
                    yolo_obj_list.append(yolo_obj)

        return yolo_obj_list   
    

    def _rectangle_shape_yolo_object(self, shape, img_h, img_w):
        
        label_id = self._label_id_map[shape['label']]
        if shape['label'] not in self.keys_list:
            print(shape['label'])
            return None
        
        yolo_center_x = 0.0
        yolo_center_y = 0.0
        yolo_w = 0.0
        yolo_h = 0.0

        def __get_object_desc(obj_coordinate_list):
            __get_dist = lambda int_list: max(int_list) - min(int_list)
            
            x_lists = [coordinate[0] for coordinate in obj_coordinate_list]        
            y_lists = [coordinate[1] for coordinate in obj_coordinate_list]
            
            return min(x_lists), __get_dist(x_lists), min(y_lists), __get_dist(y_lists)
        
        obj_x_min, obj_w, obj_y_min, obj_h = __get_object_desc(shape['points'])
                    
        yolo_center_x= round(float((obj_x_min + obj_w / 2.0) / img_w), 6)
        yolo_center_y = round(float((obj_y_min + obj_h / 2.0) / img_h), 6)
        yolo_w = round(float(obj_w / img_w), 6)
        yolo_h = round(float(obj_h / img_h), 6)

        if yolo_center_x < 0  or yolo_center_y < 0 or yolo_w < 0 or yolo_h < 0:
            return None
        
        return label_id, yolo_center_x, yolo_center_y, yolo_w, yolo_h       

    
    def _save_yolo_label(self, json_name, label_dir_path, target_dir, yolo_obj_list):
        txt_path = os.path.join(label_dir_path, 
                                target_dir, 
                                json_name.replace('.json', '.txt'))

        with open(txt_path, 'w+') as f:
            for yolo_obj in yolo_obj_list:
                    f.write(" ".join(map(str, yolo_obj)) + '\n')


    def _save_yolo_image(self, json_name, image_dir_path, target_dir):

        img_name = json_name.replace('.json', '.png')
        img_path = os.path.join(image_dir_path, target_dir,img_name)
        
        if not os.path.exists(img_path):
            # 원본 이미지 경로
            img_original_path = os.path.join(self._json_dir, json_name.replace('.json', '.jpg'))
            # 새로 만든 YoloDataset 디렉토리의 train/ 또는 val/ 폴더로 이미지 복사
            dir = os.path.join(self._image_dir_path, target_dir)
            img_destination_path = os.path.join(self._image_dir_path, target_dir, img_name)
            print('#####')
            print(img_destination_path)
            #if os.path.exists(img_destination_path):
            shutil.copy(img_original_path, img_destination_path)
            return img_destination_path
            # else:
            #     return None


        else:
            return img_path
    
    def _save_dataset_yaml(self):
        yaml_path = os.path.join(self._save_path_pfx, 'dataset.yaml')

        with open(yaml_path, 'w+') as yaml_file:
            yaml_file.write('train: %s\n' % \
                            os.path.join(self._image_dir_path, 'train/'))
            yaml_file.write('val: %s\n\n' % \
                            os.path.join(self._image_dir_path, 'val/'))
            yaml_file.write('nc: %i\n\n' % len(self._label_id_map))
            
            names_str = ''
            for label, _ in self._label_id_map.items():
                names_str += "'%s', " % label
            names_str = names_str.rstrip(', ')
            yaml_file.write('names: [%s]' % names_str)
    

if __name__ == '__main__':
    convertor = Labelme2YOLO(json_dir='/home/wt/바탕화면/morai')
    convertor.convert(val_size=0.1)
