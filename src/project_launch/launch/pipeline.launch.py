# Imports
import os
import yaml
from pathlib import Path

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, OpaqueFunction
from launch_ros.actions import Node
from launch_xml.launch_description_sources import XMLLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


CAMERA_IDS = ("0", "2")


def load_preprocessing(context, base_path, launch_file_path, camera_id):
    """Include a fresh preprocessing launch instance for one camera."""
    preprocessing_path = base_path / "preprocessing" / f"preprocessing_{camera_id}.yaml"

    with open(preprocessing_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    # Create a NEW launch-description source for each camera. Reusing the same
    # XMLLaunchDescriptionSource can reuse the same Node action objects, causing
    # ROS 2 launch to report that an action was executed more than once.
    launch_source = XMLLaunchDescriptionSource(launch_file_path)

    return [
        IncludeLaunchDescription(
            launch_source,
            launch_arguments={key: str(value) for key, value in config.items()}.items(),
        )
    ]


def make_camera_nodes(base_path, camera_id):
    """Create the nodes that have camera-specific configuration files."""
    segmentation_config = str(
        base_path / "segmentation" / f"seg_{camera_id}.yaml"
    )
    data_config = str(base_path / "data" / f"data_{camera_id}.yaml")
    coloring_config = str(
        base_path / "coloring" / f"coloring_{camera_id}.yaml"
    )
    lidar_config = str(base_path / "lidar" / f"lidar_{camera_id}.yaml")

    return [
        Node(
            package="lidar",
            executable="lidar_color",
            name=f"lidar_color_cam{camera_id}",
            parameters=[lidar_config, {"camera": int(camera_id)}],
            prefix="xterm -e",
        ),
        Node(
            package="segmentation_package",
            executable="yolo_semantic",
            name=f"yolo_semantic_cam{camera_id}",
            parameters=[segmentation_config, {"camera": int(camera_id)}],
            prefix="xterm -e",
        ),
        Node(
            package="data_package",
            executable="pubsub",
            name=f"pubsub_cam{camera_id}",
            parameters=[data_config, {"camera": int(camera_id)}],
            prefix="xterm -hold -e",
        ),
        Node(
            package="own_coloring",
            executable="coloring_semantic",
            name=f"coloring_semantic_cam{camera_id}",
            parameters=[coloring_config, {"camera": int(camera_id)}],
            prefix="xterm -e",
        ),
    ]


def generate_launch_description():
    # Resolve the package configuration directory.
    share_path = Path(get_package_share_directory("project_launch"))
    workspace_path = share_path.parents[3]
    base_path = workspace_path / "src" / "project_launch" / "config"

    # Launch the raw-image preprocessing pipeline separately for cameras 0 and 2.
    preprocessing_launch_file_path = os.path.join(
        get_package_share_directory("raw_image_pipeline_ros"),
        "launch",
        "raw_image_pipeline_node.launch",
    )

    camera_actions = []
    for camera_id in CAMERA_IDS:
        camera_actions.extend(make_camera_nodes(base_path, camera_id))
        camera_actions.append(
            OpaqueFunction(
                function=lambda context, cid=camera_id: load_preprocessing(
                    context, base_path, preprocessing_launch_file_path, cid
                )
            )
        )

    return LaunchDescription(camera_actions)

