# ROS2 학습 프로젝트

이 저장소는 ROS2 (Robot Operating System 2) 학습을 위한 프로젝트들을 포함하고 있습니다.

## 📁 프로젝트 구조

### 1. ros2_study
- ROS2 기본 개념 학습
- `my_first_package`: 첫 번째 ROS2 패키지
- 기본 노드 구현 및 토픽/서비스 통신 예제

### 2. assignment_package
- ROS2 과제 및 실습 프로젝트
- 다양한 로봇 제어 예제

## 🚀 시작하기

### 필수 요구사항
- Ubuntu 20.04+ 또는 ROS2가 지원되는 OS
- ROS2 Humble 또는 최신 버전
- Python 3.8+

### 설치 및 빌드
```bash
# 워크스페이스로 이동
cd ros2_study

# 의존성 설치
rosdep install --from-paths src --ignore-src -r -y

# 빌드
colcon build

# 환경 설정
source install/setup.bash
```

### 실행 예제
```bash
# 터미널 1: 노드 실행
ros2 run my_first_package my_first_node

# 터미널 2: 노드 목록 확인
ros2 node list

# 터미널 3: 토픽 확인
ros2 topic list
```

## 📚 학습 내용

- ROS2 노드 생성 및 관리
- 토픽 기반 통신
- 서비스 기반 통신
- 액션 기반 통신
- 파라미터 관리
- 로그 및 디버깅

## 🔧 개발 환경

- **OS**: Ubuntu Linux
- **ROS2**: Humble
- **언어**: Python
- **빌드 시스템**: Colcon

## 📝 라이선스

이 프로젝트는 교육 목적으로 제작되었습니다.

## 🤝 기여하기

1. 이 저장소를 포크합니다
2. 새로운 기능 브랜치를 생성합니다 (`git checkout -b feature/amazing-feature`)
3. 변경사항을 커밋합니다 (`git commit -m 'Add amazing feature'`)
4. 브랜치에 푸시합니다 (`git push origin feature/amazing-feature`)
5. Pull Request를 생성합니다

## 📞 문의

프로젝트에 대한 질문이나 제안사항이 있으시면 이슈를 생성해 주세요.
