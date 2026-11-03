import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/developer/ros2_ws/p2/install/data_package/share/data_package/install/data_package'
