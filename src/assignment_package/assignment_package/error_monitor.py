#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from rclpy.parameter import Parameter
from rcl_interfaces.msg import ParameterDescriptor, ParameterType
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from rcl_interfaces.msg import Log
from std_msgs.msg import String
import time
from collections import defaultdict, deque
from typing import Dict, List, Optional
import threading


class ErrorMonitor(Node):
    """
    ROS2 에러 모니터링 노드
    
    주요 기능:
    1. Topic 연결 상태 모니터링
    2. 메시지 수신률 및 지연시간 추적
    3. 에러 로그 필터링 및 중요도별 분류
    4. 실시간 상태 대시보드 제공
    """
    
    def __init__(self):
        super().__init__('error_monitor')
        
        # 파라미터 설정
        self.declare_parameter(
            'monitor_topics', 
            ['/turtle1/cmd_vel', '/turtle1/pose', '/rosout'],
            ParameterDescriptor(
                type=ParameterType.PARAMETER_STRING_ARRAY,
                description='모니터링할 Topic 목록'
            )
        )
        
        self.declare_parameter(
            'error_threshold', 
            5.0,
            ParameterDescriptor(
                type=ParameterType.PARAMETER_DOUBLE,
                description='에러로 간주할 지연시간 임계값 (초)'
            )
        )
        
        self.declare_parameter(
            'warning_threshold', 
            2.0,
            ParameterDescriptor(
                type=ParameterType.PARAMETER_DOUBLE,
                description='경고로 간주할 지연시간 임계값 (초)'
            )
        )
        
        self.declare_parameter(
            'min_message_rate', 
            0.1,
            ParameterDescriptor(
                type=ParameterType.PARAMETER_DOUBLE,
                description='최소 메시지 수신률 (Hz)'
            )
        )
        
        self.declare_parameter(
            'log_level_filter', 
            ['ERROR', 'FATAL'],
            ParameterDescriptor(
                type=ParameterType.PARAMETER_STRING_ARRAY,
                description='출력할 로그 레벨 필터'
            )
        )
        
        # 모니터링할 Topic 목록
        self.monitor_topics = self.get_parameter('monitor_topics').value
        self.error_threshold = self.get_parameter('error_threshold').value
        self.warning_threshold = self.get_parameter('warning_threshold').value
        self.min_message_rate = self.get_parameter('min_message_rate').value
        self.log_level_filter = self.get_parameter('log_level_filter').value
        
        # monitor_topics가 문자열인 경우 리스트로 변환
        if isinstance(self.monitor_topics, str):
            self.monitor_topics = [self.monitor_topics]
        
        # 상태 추적을 위한 변수들
        self.topic_stats = defaultdict(lambda: {
            'message_count': 0,
            'last_message_time': None,
            'connection_status': 'unknown',
            'message_rate': 0.0,
            'last_delay': 0.0,
            'error_count': 0,
            'warning_count': 0
        })
        
        self.error_logs = deque(maxlen=100)  # 최근 100개 에러 로그 저장
        self.system_status = 'OK'
        
        # QoS 설정
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            depth=10
        )
        
        # 구독자들 생성
        self._subscriptions = {}
        self._create_subscriptions()
        
        # 로그 구독자 (rosout은 시스템 로그이므로 별도 처리)
        try:
            self.log_subscription = self.create_subscription(
                Log,
                '/rosout',
                self._log_callback,
                qos
            )
        except Exception as e:
            self.get_logger().warning(f'rosout 구독 실패: {e}')
            self.log_subscription = None
        
        # 진단 메시지 구독자
        try:
            self.diagnostic_subscription = self.create_subscription(
                DiagnosticArray,
                '/diagnostics',
                self._diagnostic_callback,
                qos
            )
        except Exception as e:
            self.get_logger().warning(f'diagnostics 구독 실패: {e}')
            self.diagnostic_subscription = None
        
        # 상태 출력용 타이머
        self.status_timer = self.create_timer(2.0, self._publish_status)
        
        # 통계 계산용 타이머
        self.stats_timer = self.create_timer(1.0, self._calculate_stats)
        
        # 헬스체크 타이머
        self.health_timer = self.create_timer(5.0, self._health_check)
        
        self.get_logger().info(f'에러 모니터링 노드 시작됨. 모니터링 Topic: {self.monitor_topics}')
    
    def _create_subscriptions(self):
        """모니터링할 Topic들에 대한 구독자 생성"""
        for topic in self.monitor_topics:
            try:
                # 일반적인 메시지 타입으로 구독 시도
                subscription = self.create_subscription(
                    String,
                    topic,
                    lambda msg, t=topic: self._message_callback(msg, t),
                    10
                )
                self._subscriptions[topic] = subscription
                self.get_logger().info(f'Topic {topic} 모니터링 시작')
            except Exception as e:
                self.get_logger().warning(f'Topic {topic} 구독 실패: {e}')
    
    def _message_callback(self, msg, topic):
        """메시지 수신 콜백"""
        current_time = time.time()
        stats = self.topic_stats[topic]
        
        # 메시지 수신 시간 업데이트
        if stats['last_message_time'] is not None:
            delay = current_time - stats['last_message_time']
            stats['last_delay'] = delay
            
            # 지연시간 기반 에러/경고 판단
            if delay > self.error_threshold:
                stats['error_count'] += 1
                self._log_error(topic, f'메시지 지연시간 초과: {delay:.2f}초')
            elif delay > self.warning_threshold:
                stats['warning_count'] += 1
                self._log_warning(topic, f'메시지 지연시간 경고: {delay:.2f}초')
        
        stats['last_message_time'] = current_time
        stats['message_count'] += 1
        stats['connection_status'] = 'connected'
    
    def _log_callback(self, msg):
        """ROS 로그 메시지 콜백"""
        try:
            # 로그 레벨 필터링
            if hasattr(msg, 'level') and msg.level in self.log_level_filter:
                error_info = {
                    'timestamp': time.time(),
                    'level': msg.level,
                    'name': getattr(msg, 'name', 'unknown'),
                    'msg': getattr(msg, 'msg', ''),
                    'file': getattr(msg, 'file', ''),
                    'function': getattr(msg, 'function', ''),
                    'line': getattr(msg, 'line', 0)
                }
                
                self.error_logs.append(error_info)
                
                # 중요 에러 로그 출력
                if msg.level in ['ERROR', 'FATAL']:
                    self.get_logger().error(
                        f"[{error_info['name']}] {error_info['msg']} "
                        f"(at {error_info['file']}:{error_info['line']} in {error_info['function']})"
                    )
        except Exception as e:
            self.get_logger().warning(f'로그 콜백 처리 중 오류: {e}')
    
    def _diagnostic_callback(self, msg):
        """진단 메시지 콜백"""
        for status in msg.status:
            if status.level in [DiagnosticStatus.ERROR, DiagnosticStatus.WARN]:
                self._log_error(
                    f"diagnostic_{status.name}",
                    f"{status.message} - {[kv.key + ':' + str(kv.value) for kv in status.values]}"
                )
    
    def _calculate_stats(self):
        """통계 계산"""
        current_time = time.time()
        
        for topic, stats in self.topic_stats.items():
            if stats['last_message_time'] is not None:
                # 메시지 수신률 계산
                time_diff = current_time - stats['last_message_time']
                if time_diff > 0:
                    stats['message_rate'] = 1.0 / time_diff
                
                # 연결 상태 확인
                if time_diff > 10.0:  # 10초 이상 메시지 없으면 연결 끊김
                    stats['connection_status'] = 'disconnected'
                    if stats['connection_status'] != 'disconnected':
                        self._log_error(topic, 'Topic 연결 끊김')
                        stats['connection_status'] = 'disconnected'
    
    def _health_check(self):
        """시스템 헬스체크"""
        total_errors = sum(stats['error_count'] for stats in self.topic_stats.values())
        total_warnings = sum(stats['warning_count'] for stats in self.topic_stats.values())
        
        # 시스템 상태 결정
        if total_errors > 10:
            self.system_status = 'CRITICAL'
        elif total_errors > 5 or total_warnings > 10:
            self.system_status = 'WARNING'
        else:
            self.system_status = 'OK'
        
        # 중요 에러가 있는 경우 상태 출력
        if self.system_status != 'OK':
            self.get_logger().warning(
                f'시스템 상태: {self.system_status} '
                f'(에러: {total_errors}, 경고: {total_warnings})'
            )
    
    def _publish_status(self):
        """상태 정보 출력"""
        self.get_logger().info('=== Topic 상태 요약 ===')
        
        for topic, stats in self.topic_stats.items():
            status_icon = {
                'connected': '🟢',
                'disconnected': '🔴',
                'unknown': '⚪'
            }.get(stats['connection_status'], '⚪')
            
            self.get_logger().info(
                f"{status_icon} {topic}: "
                f"연결={stats['connection_status']}, "
                f"메시지={stats['message_count']}, "
                f"에러={stats['error_count']}, "
                f"경고={stats['warning_count']}"
            )
        
        if self.error_logs:
            self.get_logger().info(f'최근 에러 로그 수: {len(self.error_logs)}')
    
    def _log_error(self, source: str, message: str):
        """에러 로그 기록"""
        error_entry = {
            'timestamp': time.time(),
            'source': source,
            'message': message,
            'type': 'ERROR'
        }
        self.error_logs.append(error_entry)
        self.get_logger().error(f'[{source}] {message}')
    
    def _log_warning(self, source: str, message: str):
        """경고 로그 기록"""
        warning_entry = {
            'timestamp': time.time(),
            'source': source,
            'message': message,
            'type': 'WARNING'
        }
        self.error_logs.append(warning_entry)
        self.get_logger().warning(f'[{source}] {message}')
    
    def get_topic_stats(self) -> Dict:
        """현재 Topic 통계 반환"""
        return dict(self.topic_stats)
    
    def get_error_logs(self) -> List:
        """에러 로그 목록 반환"""
        return list(self.error_logs)
    
    def get_system_status(self) -> str:
        """시스템 상태 반환"""
        return self.system_status


def main(args=None):
    rclpy.init(args=args)
    
    try:
        error_monitor = ErrorMonitor()
        rclpy.spin(error_monitor)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f'에러 모니터링 노드 실행 중 오류 발생: {e}')
    finally:
        if 'error_monitor' in locals():
            error_monitor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
