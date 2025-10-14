from setuptools import find_packages, setup

package_name = 'text_turtle_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Vitalii Kudinov',
    maintainer_email='"v.kudinov@g.nsu.ru"',
    description='A simple text control for Turtlesim',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'text_to_cmd_vel = text_turtle_control.text_to_cmd_vel:main'
        ],
    },
)
