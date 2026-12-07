import os

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode

def generate_launch_description():
    container = ComposableNodeContainer(
        name='camera_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='camera_ros',
                plugin='camera::CameraNode',
                parameters=[{
                    'camera': 0,
                    'width': 640,
                    'height': 480,
                    'format': 'RGB888',
                    'frame_id': 'camera_link_optical',
                }],
            ),
        ],
        output='screen',
    )

    return LaunchDescription([container])

    # camera = IncludeLaunchDescription(
    #     PythonLaunchDescriptionSource([
    #         PathJoinSubstitution([FindPackageShare('camera_ros'), 'launch', 'camera.launch.py'])
    #     ]),
    #     launch_arguments={
    #         'width': '640',
    #         'height': '480',
    #         'frame_id': 'camera_link_optical',
    #     }.items(),
    # )

    # return LaunchDescription([
    #     camera
    # ])