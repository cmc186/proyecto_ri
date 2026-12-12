# Imports definition
import yaml
from launch_ros.actions import Node
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration

# Include preprocessing launch
import os
from pathlib import Path
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_xml.launch_description_sources import XMLLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def load_preprocessing(context, base_path, path):

    camera_id = LaunchConfiguration('camera').perform(context)

    prepro_path = base_path / 'preprocessing' / f'preprocessing_{camera_id}.yaml'

    with open(prepro_path, 'r') as file:
        config = yaml.safe_load(file) or {}

    return [
        IncludeLaunchDescription(
            path,
            launch_arguments={
                key: str(val) for key, val in config.items()
            }.items()
        )
    ]

def generate_launch_description():

    # Declare camera
    camera = DeclareLaunchArgument(
        'camera',
        default_value = '0',
        description = 'Camera identifier'
    )


    # Define base config route
    share_path = Path(get_package_share_directory('project_launch'))

    # Workspace root (package)
    workspace_path = share_path.parents[3]

    # Source configuration directory
    base_path = workspace_path /'src'/'project_launch'/'config'


    
    # Declare the different configs-> pathjoin: working with promises
    seg_config =  PathJoinSubstitution([
        str(base_path),
        'segmentation',
        ['seg_', LaunchConfiguration('camera'), '.yaml']
    ])

    data_config = PathJoinSubstitution([
        str(base_path),
        'data',
        ['data_', LaunchConfiguration('camera'), '.yaml']
    ])


    coloring_config = PathJoinSubstitution([
        str(base_path),
        'coloring',
        ['coloring_', LaunchConfiguration('camera'), '.yaml']
    ])

    # Define the different nodes
    yolo_sem_node = Node(
        package = 'segmentation_package',
        executable = "yolo_semantic",
        # executable = "yolo_instance",
        parameters = [seg_config],
        prefix='xterm -e'

    )

    lidar = Node(
        package="lidar",
        executable="lidar_color",
        prefix="xterm -e",
    )

    # yolo_inst_node = Node(
    #     package = 'segmentation_package',
    #     # executable = "yolo_semantic",
    #     executable = "yolo_instance",
    #     parameters = [seg_config],
    #     prefix='xterm -e'
    #
    # )

    data_node = Node(
            package = 'data_package',
            executable = "pubsub",
            parameters = [data_config],
            prefix='xterm -hold -e'

        )

    coloring_node = Node(
            package = 'own_coloring',
            executable = "coloring_semantic",
            prefix= 'xterm -e',
            parameters = [coloring_config]
        )


    # Read yaml args
    path = XMLLaunchDescriptionSource(os.path.join(
        get_package_share_directory('raw_image_pipeline_ros'), 
        'launch',
        'raw_image_pipeline_node.launch' 
        )
    )
    preprocessing = OpaqueFunction(
    function=lambda context: load_preprocessing(context, base_path, path)
)

    # Define actions to conduct
    actions = LaunchDescription([
        camera,
        preprocessing,
        yolo_sem_node,
        lidar,
        # yolo_inst_node,
        coloring_node,
        data_node
    ])

    return actions

