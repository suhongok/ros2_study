#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    """에러 모니터링 노드 실행을 위한 Launch 파일"""
    
    # 패키지 경로 가져오기
    pkg_share = get_package_share_directory('assignment_package')
    
    # 설정 파일 경로
    config_file = os.path.join(pkg_share, 'config', 'error_monitor_config.yaml')
    
    # Launch 인자들
    monitor_topics_arg = DeclareLaunchArgument(
        'monitor_topics',
        default_value='turtle1/cmd_vel,turtle1/pose,rosout,diagnostics',
        description='모니터링할 Topic 목록 (쉼표로 구분)'
    )
    
    error_threshold_arg = DeclareLaunchArgument(
        'error_threshold',
        default_value='5.0',
        description='에러로 간주할 지연시간 임계값 (초)'
    )
    
    warning_threshold_arg = DeclareLaunchArgument(
        'warning_threshold',
        default_value='2.0',
        description='경고로 간주할 지연시간 임계값 (초)'
    )
    
    # 에러 모니터링 노드
    error_monitor_node = Node(
        package='assignment_package',
        executable='error_monitor',
        name='error_monitor',
        output='screen',
        parameters=[
            config_file,
            {
                'monitor_topics': LaunchConfiguration('monitor_topics').split(','),
                'error_threshold': LaunchConfiguration('error_threshold'),
                'warning_threshold': LaunchConfiguration('warning_threshold'),
            }
        ],
        arguments=['--ros-args', '--log-level', 'error_monitor:=INFO'],
        emulate_tty=True
    )
    
    # 시작 메시지
    start_info = LogInfo(
        msg=f'에러 모니터링 노드 시작됨. 설정 파일: {config_file}'
    )
    
    return LaunchDescription([
        monitor_topics_arg,
        error_threshold_arg,
        warning_threshold_arg,
        start_info,
        error_monitor_node
    ])
