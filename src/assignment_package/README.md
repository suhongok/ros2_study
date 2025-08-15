# Assignment Package with Error Monitoring

ROS2 기반 에러 모니터링 시스템이 포함된 패키지입니다.

## 주요 기능

### 1. 에러 모니터링 노드 (`error_monitor`)

- **Topic 상태 모니터링**: 연결 상태, 메시지 수신률, 지연시간 추적
- **에러 필터링**: 중요도에 따른 에러 분류 및 필터링
- **실시간 상태 대시보드**: Topic별 상태 정보 출력
- **시스템 헬스체크**: 전체 시스템 상태 모니터링

### 2. 모니터링 대상

- `/turtle1/cmd_vel`: 거북이 제어 명령
- `/turtle1/pose`: 거북이 위치 정보
- `/rosout`: ROS 시스템 로그
- `/diagnostics`: 시스템 진단 정보

## 설치 및 빌드

```bash
# 워크스페이스로 이동
cd ros2_study

# 의존성 설치
rosdep install --from-paths src --ignore-src -r -y

# 패키지 빌드
colcon build --packages-select assignment_package

# 환경 설정
source install/setup.bash
```

## 사용법

### 1. 에러 모니터링 노드만 실행

```bash
# 기본 설정으로 실행
ros2 launch assignment_package error_monitor.launch.py

# 커스텀 Topic으로 실행
ros2 launch assignment_package error_monitor.launch.py monitor_topics:='topic1,topic2,topic3'

# 임계값 조정
ros2 launch assignment_package error_monitor.launch.py \
  error_threshold:=3.0 \
  warning_threshold:=1.0
```

### 2. 통합 시스템 실행

```bash
# 모든 기능 포함하여 실행
ros2 launch assignment_package complete_system.launch.py

# 모니터링 비활성화
ros2 launch assignment_package complete_system.launch.py enable_monitoring:=false
```

### 3. 직접 노드 실행

```bash
# 에러 모니터링 노드
ros2 run assignment_package error_monitor

# 파라미터와 함께 실행
ros2 run assignment_package error_monitor --ros-args \
  -p monitor_topics:="['/topic1', '/topic2']" \
  -p error_threshold:=5.0
```

## 설정 파일

`config/error_monitor_config.yaml`에서 다음 설정을 조정할 수 있습니다:

```yaml
error_monitor:
  ros__parameters:
    # 모니터링할 Topic 목록
    monitor_topics:
      - '/turtle1/cmd_vel'
      - '/turtle1/pose'
      - '/rosout'
      - '/diagnostics'
    
    # 에러 임계값 (초)
    error_threshold: 5.0
    
    # 경고 임계값 (초)
    warning_threshold: 2.0
    
    # 최소 메시지 수신률 (Hz)
    min_message_rate: 0.1
    
    # 출력할 로그 레벨 필터
    log_level_filter:
      - 'ERROR'
      - 'FATAL'
      - 'WARN'
```

## 출력 예시

### Topic 상태 요약
```
=== Topic 상태 요약 ===
🟢 /turtle1/cmd_vel: 연결=connected, 메시지=150, 에러=0, 경고=2
🟢 /turtle1/pose: 연결=connected, 메시지=150, 에러=0, 경고=0
🟢 /rosout: 연결=connected, 메시지=45, 에러=3, 경고=8
```

### 에러 로그
```
[ERROR] [error_monitor]: [/turtle1/cmd_vel] 메시지 지연시간 초과: 6.23초
[ERROR] [rosout]: [turtle_teleop] Connection timeout
[WARNING] [error_monitor]: [/turtle1/pose] 메시지 지연시간 경고: 2.15초
```

## 모니터링 지표

### 1. 연결 상태
- 🟢 **connected**: 정상 연결
- 🔴 **disconnected**: 연결 끊김
- ⚪ **unknown**: 상태 불명

### 2. 시스템 상태
- **OK**: 정상 상태
- **WARNING**: 경고 상태 (에러 > 5 또는 경고 > 10)
- **CRITICAL**: 위험 상태 (에러 > 10)

### 3. 에러 분류
- **지연시간 초과**: 설정된 임계값을 초과하는 메시지 지연
- **연결 끊김**: 10초 이상 메시지 수신 없음
- **로그 에러**: ERROR/FATAL 레벨의 시스템 로그
- **진단 경고**: 시스템 진단 정보의 경고/에러

## 고급 기능

### 1. 동적 Topic 추가
런타임에 새로운 Topic을 모니터링에 추가할 수 있습니다:

```bash
# 파라미터 업데이트
ros2 param set /error_monitor monitor_topics "['/new_topic', '/another_topic']"
```

### 2. 실시간 통계 조회
```bash
# Topic 통계 확인
ros2 param get /error_monitor topic_stats

# 에러 로그 확인
ros2 param get /error_monitor error_logs

# 시스템 상태 확인
ros2 param get /error_monitor system_status
```

### 3. 로그 레벨 조정
```bash
# 디버그 정보 출력
ros2 run assignment_package error_monitor --ros-args --log-level error_monitor:=DEBUG

# 에러만 출력
ros2 run assignment_package error_monitor --ros-args --log-level error_monitor:=ERROR
```

## 문제 해결

### 1. Topic 구독 실패
- Topic이 존재하는지 확인: `ros2 topic list`
- 메시지 타입 확인: `ros2 topic info /topic_name`
- 권한 문제 확인: `ros2 topic echo /topic_name`

### 2. 성능 문제
- 모니터링 Topic 수 줄이기
- 타이머 주기 조정
- 로그 레벨 필터 강화

### 3. 메모리 사용량
- 에러 로그 저장 개수 조정 (`maxlen` 파라미터)
- 불필요한 Topic 제거
- 주기적인 로그 정리

## 개발 및 확장

### 1. 새로운 모니터링 지표 추가
`ErrorMonitor` 클래스에 새로운 메서드를 추가하여 추가적인 모니터링 기능을 구현할 수 있습니다.

### 2. 외부 시스템 연동
- 데이터베이스 저장
- 웹 대시보드 연동
- 알림 시스템 연동

### 3. 커스텀 에러 처리
사용자 정의 에러 처리 로직을 추가하여 특정 상황에 대한 대응을 구현할 수 있습니다.

## 라이선스

TODO: License declaration

