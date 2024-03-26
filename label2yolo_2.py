import os
import json

def get_unique_signal_values_from_directory(directory_path):
    unique_signal_values = set()
    for filename in os.listdir(directory_path):
        if filename.endswith(".json"):
            with open(os.path.join(directory_path, filename), 'r') as json_file:
                data = json.load(json_file)
                objects = data.get("objects", [])
                for obj in objects:
                    signal = obj["attribute"].get("signal", "")
                    unique_signal_values.add(signal)
    return list(unique_signal_values)

def convert_signal_to_index(signal):
    signal_dict = {
        'green arrow(down)': 0,
        'green arrow and green arrow': 1,
        'red': 2,
        'green and green arrow': 3,
        'green arrow': 4,
        'etc': 5,
        'green': 6,
        'yellow': 7,
        'red and yellow': 8,
        'green and yellow': 9,
        'red and green arrow': 10
    }
    return signal_dict.get(signal, None)

def convert_coordinates_to_yolo(obj, width, height):
    try:
        top, left, h, w = obj["data"][0][1], obj["data"][0][0], obj["data"][1][1] - obj["data"][0][1], obj["data"][1][0] - obj["data"][0][0]
    except KeyError:
        print(f"Error: 'data' key not found in object {obj}. Skipping this object.")
        return None

    x_center = (left + w / 2) / width
    y_center = (top + h / 2) / height
    x_width = w / width
    y_height = h / height
    return [x_center, y_center, x_width, y_height]

def create_yolo_label_file(json_path, output_dir, width, height):
    with open(json_path, 'r') as json_file:
        label_data = json.load(json_file)

    objects = label_data.get("objects", [])

    filename = os.path.splitext(os.path.basename(json_path))[0]
    output_path = os.path.join(output_dir, filename + ".txt")

    with open(output_path, 'w') as output_file:
        for obj in objects:
            signal = obj["attribute"].get("signal", "")
            signal_index = convert_signal_to_index(signal)

            if signal_index is not None:  # -1이 아닌 경우에만 처리
                try:
                    yolo_coordinates = convert_coordinates_to_yolo(obj, width, height)
                    if yolo_coordinates is not None:
                        output_file.write(f"{signal_index} {' '.join(map(str, yolo_coordinates))}\n")
                except KeyError as e:
                    print(f"Error: {e}. Skipping this object in {json_path}.")

if __name__ == "__main__":
    directory_path = r"C:\\Users\\kwt98\\Downloads\\data\\1-1\\Validation\\labels"
    output_directory = r"C:\\Users\\kwt98\\Downloads\\data\\1-1\\Validation\\yolo_labels"
    width, height = 1920, 1080

    if not os.path.exists(output_directory):
        os.makedirs(output_directory)

    for filename in os.listdir(directory_path):
        if filename.endswith(".json"):
            json_path = os.path.join(directory_path, filename)
            create_yolo_label_file(json_path, output_directory, width, height)

    print("YOLO 형식 라벨 파일이 생성되었습니다.")
