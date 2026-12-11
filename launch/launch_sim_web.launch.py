import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def print_phone_url(context):
    """启动时打印手机访问地址。"""
    import subprocess
    try:
        ip = subprocess.check_output(['hostname', '-I']).decode().split()[0]
    except Exception:
        ip = '<电脑IP>'
    print('\n' + '=' * 60)
    print(f'  手机控制页面: http://{ip}:8000/teleop.html')
    print(f'  摄像头画面:   http://{ip}:8080/stream?topic=/camera/image_raw')
    print('=' * 60 + '\n')
    return []

def generate_launch_description():
    package_name = 'robot'

    world = LaunchConfiguration('world')
    web = LaunchConfiguration('web')

    declare_world = DeclareLaunchArgument(
        'world',
        default_value=os.path.join(
            get_package_share_directory(package_name), 'worlds', 'empty.world'),
        description='Path to the Gazebo world file to load')

    declare_web = DeclareLaunchArgument(
        'web', default_value='true',
        description='是否启动 rosbridge、cmd_vel 转发、网页服务和 web_video_server')

    # 复用现有的仿真 launch
    sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory(package_name),
            'launch', 'launch_sim.launch.py')]),
        launch_arguments={'world': world}.items()
    )

    # 1) /cmd_vel -> /diff_cont/cmd_vel_unstamped
    cmd_vel_relay = Node(
        package='topic_tools',
        executable='relay',
        arguments=['/cmd_vel', '/diff_cont/cmd_vel_unstamped'],
        output='screen',
        condition=IfCondition(web),
    )

    # 2) rosbridge websocket（手机网页用）
    rosbridge = Node(
        package='rosbridge_server',
        executable='rosbridge_websocket',
        parameters=[{'port': 9090, 'address': '0.0.0.0'}],
        output='screen',
        condition=IfCondition(web),
    )

    # 3) 摄像头 MJPEG 流
    web_video = Node(
        package='web_video_server',
        executable='web_video_server',
        parameters=[{'port': 8080, 'address': '0.0.0.0'}],
        output='screen',
        condition=IfCondition(web),
    )

    # 4) teleop.html 静态网页服务
    http_server = ExecuteProcess(
        cmd=['python3', '-m', 'http.server', '8000'],
        cwd=os.path.join(get_package_share_directory(package_name), 'web'),
        output='screen',
        condition=IfCondition(web),
    )

    return LaunchDescription([
        declare_world,
        declare_web,
        sim,
        cmd_vel_relay,
        rosbridge,
        web_video,
        http_server,
        OpaqueFunction(function=print_phone_url),
    ])