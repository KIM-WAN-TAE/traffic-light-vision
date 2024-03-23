# import json
# from pathlib import Path

# def get_unique_signal_values(json_file):
#     unique_signal_values = set()  # 중복을 제거한 signal 값들을 저장할 집합(set)
    
#     with open(json_file, "r") as f:
#         data = json.load(f)
        
#         # "objects" 키의 값으로부터 "class_name"이 "vehicular_signal"인 부분에서 "attribute"의 "signal" 값을 추출
#         for obj in data.get("objects", []):
#             class_name = obj.get("class_name")
#             if class_name == "vehicular_signal":
#                 attribute = obj.get("attribute", {})
#                 signal_value = attribute.get("signal")
#                 if signal_value:
#                     unique_signal_values.add(signal_value)
    
#     # 집합을 리스트로 변환하여 반환
#     return list(unique_signal_values)

# if __name__ == "__main__":
#     json_file = "JSON2YOLO/512_DD_0022_CF_024.json"  # JSON 파일의 경로를 적절히 지정
    
#     unique_signal_values = get_unique_signal_values(json_file)
    
#     print("고유한 signal 값 리스트:", unique_signal_values)

import json
from pathlib import Path

def get_unique_signal_values_from_directory(directory):
    unique_signal_values = set()  # 중복을 제거한 signal 값들을 저장할 집합(set)

    # 디렉토리 안에 있는 모든 JSON 파일에 대해 처리
    for json_file in Path(directory).glob("*.json"):
        with open(json_file, "r") as f:
            data = json.load(f)

            # "objects" 키의 값으로부터 "class_name"이 "vehicular_signal"인 부분에서 "attribute"의 "signal" 값을 추출
            for obj in data.get("objects", []):
                class_name = obj.get("class_name")
                if class_name == "vehicular_signal":
                    attribute = obj.get("attribute", {})
                    signal_value = attribute.get("signal")
                    if signal_value:
                        unique_signal_values.add(signal_value)

    # 집합을 리스트로 변환하여 반환
    return list(unique_signal_values)

if __name__ == "__main__":
    directory_path = r"C:\\Users\\kwt98\\Downloads\\data\\1-1\\Validation\\labels"  # 디렉토리의 경로를 적절히 지정
    
    unique_signal_values = get_unique_signal_values_from_directory(directory_path)
    
    print("디렉토리 내 모든 JSON 파일에서의 고유한 signal 값 리스트:", unique_signal_values)


['green arrow(down)', 'green arrow and green arrow', 'red', 'green and green arrow', 'green arrow', 'etc', 'green', 'yellow', 'red and yellow', 'green and yellow', 'red and green arrow']

