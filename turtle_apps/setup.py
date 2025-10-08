from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'turtle_apps'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Vitalii Kudinov',
    maintainer_email='v.kudinov@g.nsu.ru',
    description='Examples of action/service/parameter usage with Threading',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'teleport_service_server = turtle_apps.teleport_service_server:main',
            'draw_shape_action_server = turtle_apps.draw_shape_action_server:main',
            'draw_shape_action_client = turtle_apps.draw_shape_action_client:main',
            'turtle_disco = turtle_apps.dynamic_parameter:main'
        ],
    },
)
