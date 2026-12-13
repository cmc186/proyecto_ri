from glob import glob
from setuptools import find_packages, setup
package_name = 'lidar'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
         ('share/' + package_name,glob('lidar/*.yaml')),

         ('share/' + package_name, ['package.xml']),
            ('share/' + package_name,glob('lidar/*.txt'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='developer',
    maintainer_email='cmc186@alu.ua.es',
    description='Color LiDAR using segmentation data from YOLO.',
    license='Apacha License 2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'lidar_color = lidar.lidar_color:main',
        ],
    },
    options={
        'build_scripts': {
            'executable': '/usr/bin/python3',
        },
    },
)
