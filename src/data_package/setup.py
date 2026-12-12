from glob import glob
from setuptools import find_packages, setup

package_name = 'data_package'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
         ('share/' + package_name + '/distorsion_yaml',
            glob('data_package/distorsion_yaml/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Carlos Molera Canals',
    maintainer_email='cmc186@alu.ua.es',
    description='Package entailed to provide data pipeline',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'pubsub = data_package.data_pubsub:main',

        ],
    },
)
