#!/usr/bin/env python3
"""Extract an Image or CompressedImage from a stationary rosbag2 recording."""
import argparse
from pathlib import Path
import cv2
import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import Image, CompressedImage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bag', help='rosbag2 directory containing metadata.yaml')
    parser.add_argument('--topic', required=True, help='Image or CompressedImage topic')
    parser.add_argument('--output', required=True, help='Destination .png file')
    parser.add_argument('--index', type=int, default=0, help='Zero-based image index (default: 0)')
    args = parser.parse_args()
    output = Path(args.output).expanduser().resolve()
    if args.index < 0 or output.suffix.lower() != '.png':
        parser.error('--index must be nonnegative and --output must end in .png')
    if output.exists():
        parser.error(f'Refusing to overwrite {output}; choose another output filename')
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(Path(args.bag).expanduser().resolve())),
                rosbag2_py.ConverterOptions('cdr', 'cdr'))
    topics = {t.name: t.type for t in reader.get_all_topics_and_types()}
    kind = topics.get(args.topic)
    if kind not in ('sensor_msgs/msg/Image', 'sensor_msgs/msg/CompressedImage'):
        parser.error(f'{args.topic} is missing or is not an image topic. Run ros2 bag info first.')
    reader.set_filter(rosbag2_py.StorageFilter(topics=[args.topic]))
    index = 0
    while reader.has_next():
        _, data, stamp = reader.read_next()
        if index != args.index:
            index += 1
            continue
        if kind.endswith('/CompressedImage'):
            msg = deserialize_message(data, CompressedImage)
            image = cv2.imdecode(np.frombuffer(msg.data, np.uint8), cv2.IMREAD_COLOR)
        else:
            msg = deserialize_message(data, Image)
            channels = {'mono8': 1, 'rgb8': 3, 'bgr8': 3, 'rgba8': 4, 'bgra8': 4}
            count = channels.get(msg.encoding)
            if count is None:
                parser.error(f'Unsupported raw encoding {msg.encoding}; use mono8/rgb8/bgr8/rgba8/bgra8 or CompressedImage')
            if msg.step < msg.width * count or len(msg.data) < msg.height * msg.step:
                parser.error('Invalid image step/data length')
            rows = np.frombuffer(msg.data, np.uint8).reshape(msg.height, msg.step)
            image = rows[:, :msg.width * count].reshape(msg.height, msg.width, count).copy()
            code = {'mono8': cv2.COLOR_GRAY2BGR, 'rgb8': cv2.COLOR_RGB2BGR,
                    'rgba8': cv2.COLOR_RGBA2BGR, 'bgra8': cv2.COLOR_BGRA2BGR}.get(msg.encoding)
            if code is not None:
                image = cv2.cvtColor(image, code)
        if image is None:
            parser.error('Cannot decode image')
        output.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(output), image):
            parser.error(f'Cannot write {output}')
        print(f'Saved {output}: {image.shape[1]}x{image.shape[0]}, index={index}, bag_timestamp_ns={stamp}')
        return
    parser.error(f'Image index {args.index} unavailable; topic contains {index} frames')


if __name__ == '__main__':
    main()
