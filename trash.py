import os

dataset_dir = '/home/wt/바탕화면/yolov8/dataset'

# Get a list of all files in the dataset directory
all_files = os.listdir(dataset_dir)

# Filter out only the files with ".jpg" extension
jpg_files = [file for file in all_files if file.endswith('.jpg')]

# Iterate through each jpg file
for jpg_file in jpg_files:
    # Generate the corresponding json file name
    json_file = jpg_file.replace('.jpg', '.json')

    # Check if the json file exists
    json_path = os.path.join(dataset_dir, json_file)

    if not os.path.exists(json_path):
        # The corresponding json file does not exist, delete the jpg file
        jpg_path = os.path.join(dataset_dir, jpg_file)
        os.remove(jpg_path)
        print(f"Deleted {jpg_file} as the corresponding json file does not exist.")

# Filter out only the files with ".jpg" extension
json_files = [file for file in all_files if file.endswith('.json')]

# Iterate through each jpg file
for json_file in json_files:
    # Generate the corresponding json file name
    jpg_file = json_file.replace('.json', '.jpg')

    # Check if the json file exists
    jpg_path = os.path.join(dataset_dir, jpg_file)

    if not os.path.exists(jpg_path):
        # The corresponding json file does not exist, delete the jpg file
        json_path = os.path.join(dataset_dir, json_file)
        os.remove(json_path)
        print(f"Deleted {json_file} as the corresponding json file does not exist.")