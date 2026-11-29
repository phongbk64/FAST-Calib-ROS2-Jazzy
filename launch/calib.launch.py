"""Run one calibration scene from a ROS 2 parameter file."""
from pathlib import Path
import math
import cv2
import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def start_calibration(context):
    config = Path(LaunchConfiguration('params_file').perform(context)).expanduser().resolve()
    with config.open(encoding='utf-8') as stream:
        params = yaml.safe_load(stream)['/**']['ros__parameters']
    for key in ('fx', 'fy', 'marker_size', 'delta_width_qr_center',
                'delta_height_qr_center', 'delta_width_circles',
                'delta_height_circles', 'circle_radius'):
        value = float(params[key])
        if not math.isfinite(value) or value <= 0:
            raise RuntimeError(f'Edit {config}: {key} must be your positive measured/calibrated value.')
    for key in ('cx', 'cy', 'k1', 'k2', 'p1', 'p2', 'k3'):
        if not math.isfinite(float(params[key])):
            raise RuntimeError(f'{key} must be finite in {config}')
    for axis in ('x', 'y', 'z'):
        lower, upper = (float(params[f'{axis}_{side}']) for side in ('min', 'max'))
        if not (math.isfinite(lower) and math.isfinite(upper) and lower < upper):
            raise RuntimeError(f'Invalid {axis} distance bounds in {config}')
    if params.get('distortion_model', 'plumb_bob') != 'plumb_bob':
        raise RuntimeError('Use a plumb_bob pinhole calibration and matching image. Fisheye/equidistant is unsupported.')
    paths = {key: str(Path(params[key]).expanduser().resolve())
             for key in ('bag_path', 'image_path', 'output_path')}
    bag, output = Path(paths['bag_path']), Path(paths['output_path'])
    if not bag.exists() or (bag.is_dir() and not (bag / 'metadata.yaml').is_file()):
        raise RuntimeError(f'rosbag2 recording not found: {bag}. Copy the whole bag directory, including metadata.yaml.')
    if bag.is_file() and bag.suffix not in ('.db3', '.mcap'):
        raise RuntimeError('bag_path must be a rosbag2 directory, .db3, or .mcap.')
    image = cv2.imread(paths['image_path'])
    if image is None:
        raise RuntimeError(f'Cannot read image: {paths["image_path"]}')
    expected = (int(params.get('image_width', 0)), int(params.get('image_height', 0)))
    if image.shape[1::-1] != expected:
        raise RuntimeError(f'Image is {image.shape[1]}x{image.shape[0]}; set image_width/image_height and intrinsics for this resolution (currently {expected}).')
    _, ids, _ = cv2.aruco.detectMarkers(image, cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250))
    found = set() if ids is None else set(map(int, ids.ravel()))
    if len(found & {1, 2, 3, 4}) < int(params.get('min_detected_markers', 3)):
        raise RuntimeError(f'Target markers missing: detected {sorted(found)}. Use DICT_6X6_250 IDs 1,2,3,4; preferably all four visible.')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise RuntimeError(f'Output already contains data: {output}. Set a NEW output_path in the YAML for this run.')
    debug = LaunchConfiguration('rviz').perform(context).lower() == 'true'
    print(f'Parameters: {config}\nBag: {bag}\nImage: {paths["image_path"]}\nResults: {output}', flush=True)
    share = Path(get_package_share_directory('fast_calib'))
    return [
        Node(package='fast_calib', executable='fast_calib', name='fast_calib', output='screen',
             parameters=[str(config), paths, {'publish_debug': debug}]),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', str(share / 'rviz_cfg/fast_livo2.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ]


def generate_launch_description():
    share = Path(get_package_share_directory('fast_calib'))
    return LaunchDescription([
        DeclareLaunchArgument('params_file', default_value=str(share / 'config/qr_params.yaml'),
                              description='ROS 2 YAML file; relative data paths are resolved from the current directory.'),
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false'],
                              description='Open RViz2 and keep publishing after calibration.'),
        OpaqueFunction(function=start_calibration),
    ])
