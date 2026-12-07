from setuptools import find_packages, setup

package_name = 'segmentation_package'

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
    maintainer='Carlos Molera Canals',
    maintainer_email='cmc186@alu.ua.es',
    description='Package aimed to conduct image segmentation',
    license='Apache License 2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'yolo_semantic = segmentation_package.yolo_semantic_seg:main',
            'yolo_instance = segmentation_package.yolo_instance_seg:main'

        ],
    },
    options={
        'build_scripts': {
            'executable': '/home/developer/ros2_ws/.venv/bin/python',
        },
    },
)
