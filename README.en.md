[한국어](README.md) · **English**　 /　[All projects](https://github.com/KIM-WAN-TAE/KIM-WAN-TAE/blob/main/README.en.md)　 /　[CI](https://github.com/KIM-WAN-TAE/traffic-light-vision/actions/workflows/checks.yml)

# Traffic light vision | Labels and color

The [converter](convert_labels.py) maps 11 signal attributes to class IDs and turns two rectangle corners into normalized YOLO center, width and height values. Annotation checks run independently of inference.

## Work through one example

In the [100 × 50 example](examples/signals.json), the red box spans `(20, 10)` to `(60, 30)`. Its center is `(40, 20)`. The expected line is `2 0.4 0.4 0.4 0.4`.

```bash
python3 convert_labels.py examples out --width 100 --height 50
cat out/signals.txt
```

The converter reorders reversed corners and rejects empty boxes, coordinates outside the image and unknown classes. It leaves the input JSON and images untouched.

## Postprocessing

The [HSV classifier](color_bgr2hsv_detect.py) checks both red hue ranges, yellow and green within a detected box. End-to-end detection needs Ultralytics and trained weights. Pixel-presence rules are sensitive to glare. [ROS experiments](ros_nodes/) and [other input formats](experiments/) are separate. The five-class mission detector uses a different label map.


## Local checks

```bash
python3 -m pip install numpy opencv-python-headless
python3 -m unittest discover -s tests -v
```
