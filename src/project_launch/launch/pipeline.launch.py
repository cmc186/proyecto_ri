# Imports definition
import yaml
from launch_ros.actions import Node
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

# Include preprocessing launch
import os
from pathlib import Path
from launch.actions import IncludeLaunchDescription
from launch_xml.launch_description_sources import XMLLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():

    # Define base config route
    share_path = Path(get_package_share_directory('project_launch'))

    # Workspace root (package)
    workspace_path = share_path.parents[3]

    # Source configuration directory
    base_path = workspace_path /'src'/'project_launch'/'config'
    
    # Declare the different configs
    seg_config = DeclareLaunchArgument(
        "seg_config", 
        default_value=str(base_path / 'seg_config.yaml')
    )

    data_config = DeclareLaunchArgument(
            "data_config", 
        default_value=str(base_path / 'data_config.yaml')
        )


    # Define the different nodes
    seg_node = Node(
        package = 'segmentation_package',
        executable = "yolo_semantic",
        parameters = [
            LaunchConfiguration("seg_config")
        ],
        prefix='xterm -e'

    )

    data_node = Node(
            package = 'data_package',
            executable = "pubsub",
            parameters = [
                LaunchConfiguration("data_config"),

            ],
           prefix='xterm -hold -e'

        )

    coloring_node = Node(
            package = 'own_coloring',
            executable = "coloring_semantic",
            prefix= 'xterm -e'

        )


    # Read yaml args
    prepro_path = os.path.join(
            base_path,
            'preprocessing.yaml'
        )
    with open(prepro_path, 'r') as file:
            config = yaml.safe_load(file)   
    
 
    # Define path
    path = XMLLaunchDescriptionSource(os.path.join(
        get_package_share_directory('raw_image_pipeline_ros'), 
        'launch',
        'raw_image_pipeline_node.launch' 
        )
    )

    preprocessing = IncludeLaunchDescription(
      path,
      launch_arguments = {key:str(val) for key, val in config.items()}.items(),
    )


    # Define all the actions to conduct
    actions = LaunchDescription([
        seg_config, preprocessing, data_config,
        seg_node, coloring_node, data_node
    ])

    return actions