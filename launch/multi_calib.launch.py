"""Solve from three center records combined into output_path."""
from pathlib import Path
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('output_path', default_value=str(Path.cwd() / 'output/multi01'),
                              description='Directory containing circle_center_record.txt with three scene records.'),
        Node(package='fast_calib', executable='multi_fast_calib', name='multi_fast_calib',
             output='screen', parameters=[{'output_path': LaunchConfiguration('output_path')}]),
    ])
