#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    """완전한 시스템 실행을 위한 Launch 파일"""
    
    # 패키지 경로 가져오기
    pkg_share = get_package_share_directory('assignment_package')
    
    # 설정 파일 경로
    config_file = os.path.join(pkg_share, 'config', 'error_monitor_config.yaml')
    
    # Launch 인자들
    enable_monitoring_arg = DeclareLaunchArgument(
        'enable_monitoring',
        default_value='true',
        description='에러 모니터링 활성화 여부'
    )
    
    monitor_topics_arg = DeclareLaunchArgument(
        'monitor_topics',
        default_value='turtle1/cmd_vel,turtle1/pose,rosout,diagnostics',
        description='모니터링할 Topic 목록 (쉼표로 구분)'
    )
    
    # 에러 모니터링 노드 (조건부 실행)
    error_monitor_node = Node(
        package='assignment_package',
        executable='error_monitor',
        name='error_monitor',
        output='screen',
        parameters=[
            config_file,
            {
                'monitor_topics': LaunchConfiguration('monitor_topics').split(','),
            }
        ],
        arguments=['--ros-args', '--log-level', 'error_monitor:=INFO'],
        emulate_tty=True,
        condition=LaunchConfiguration('enable_monitoring')
    )
    
    # 시작 메시지
    start_info = LogInfo(
        msg='완전한 시스템 시작됨 (에러 모니터링 포함)'
    )
    
    return LaunchDescription([
        enable_monitoring_arg,
        monitor_topics_arg,
        start_info,
        error_monitor_node
    ])
