import os

images_dir = 'C:\\Users\\USER\\Desktop\\yolo\\train\\images'
labels_dir = 'C:\\Users\\USER\\Desktop\\yolo\\train\\labels'

# Get a list of all files in the images directory
all_images = os.listdir(images_dir)

# Get a list of all files in the labels directory
all_labels = os.listdir(labels_dir)

# Filter out only the files with ".jpg" extension
jpg_files = [file for file in all_images if file.endswith('.jpg')]

# Filter out only the files with ".txt" extension
txt_files = [file for file in all_labels if file.endswith('.txt')]

# Iterate through each txt file
for txt_file in txt_files:
    # Generate the corresponding jpg file name
    jpg_file = txt_file.replace('.txt', '.jpg')

    # Check if the jpg file exists in the images directory
    jpg_path = os.path.join(images_dir, jpg_file)

    # Read the content of the txt file
    with open(os.path.join(labels_dir, txt_file), 'r') as f:
        lines = f.readlines()

    # Check if any line in the txt file has label 1
    for line in lines:
        label = line.split()[0]  # Extract the label from the line
        if label == '1':
            # If label is 1, delete both jpg and txt files
            if os.path.exists(jpg_path):
                os.remove(jpg_path)
                print(f"Deleted {jpg_file} as it has label 1.")
            if os.path.exists(os.path.join(labels_dir, txt_file)):
                os.remove(os.path.join(labels_dir, txt_file))
                print(f"Deleted {txt_file} as it has label 1.")
            break  # Break the loop since we found label 1