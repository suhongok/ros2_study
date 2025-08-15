from setuptools import find_packages, setup

package_name = 'assignment_package'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='suhong',
    maintainer_email='suhong@todo.todo',
    description='ROS2 Assignment Package with Error Monitoring and Topic Health Check',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'error_monitor = assignment_package.error_monitor:main',
            'move_turtle = assignment_package.move_turtle:main',
            'move_kkobuk = assignment_package.move_kkobuk:main',
        ],
    },
)
