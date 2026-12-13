# Define basic imports 
from ament_index_python.packages import get_package_share_directory
from sensor_msgs.msg import Image, PointCloud2, PointField
from scipy.spatial.transform import Rotation
from sensor_msgs_py import point_cloud2
from matplotlib.widgets import Slider
from data_msgs.msg import ImgSegMask, ImgSemSeg
from std_msgs.msg import Header
import matplotlib.pyplot as plt
from yaml import load, Loader
from rclpy.node import Node
import numpy as np
import cv_bridge
import rclpy
import cv2
import os


# Define the topic to populate
PUB_TOPIC = 'colored_lidar_{i}'
# SUB_TOPIC = ['/mask_YOLO', '/hesai/pandar']
# SUB_TOPIC = ["/sem_seg_YOLO_cam_0", "/hesai/pandar"]
SUB_TOPIC = ["/sem_seg_YOLO_cam_{i}", "/rko_lio/deskewed_scan"]

# Define the msg types
PUB_MSG = PointCloud2
# SUB_MSG = [ImgSegMask, PointCloud2]
SUB_MSG = [ImgSemSeg, PointCloud2]

semantic_colors = {
    0: (1.000, 0.000, 0.000),
    1: (1.000, 0.498, 0.000),
    2: (1.000, 0.749, 0.000),
    3: (1.000, 1.000, 0.000),
    4: (0.498, 1.000, 0.000),
    5: (0.000, 0.651, 0.318),
    6: (0.000, 1.000, 0.498),
    7: (0.000, 0.502, 0.502),
    8: (0.000, 1.000, 1.000),
    9: (0.000, 0.749, 1.000),
    10: (0.000, 0.000, 1.000),
    11: (0.294, 0.000, 0.510),
    12: (0.561, 0.000, 1.000),
    13: (0.502, 0.000, 0.502),
    14: (1.000, 0.000, 1.000),
    15: (1.000, 0.412, 0.706),
    16: (1.000, 0.000, 0.498),
    17: (0.545, 0.271, 0.075),
    18: (0.502, 0.502, 0.502),
}

semantic_labels = {
    0: "road",
    1: "sidewalk",
    2: "building",
    3: "wall",
    4: "fence",
    5: "pole",
    6: "traffic light",
    7: "traffic sign",
    8: "vegetation",
    9: "terrain",
    10: "sky",
    11: "person",
    12: "rider",
    13: "car",
    14: "truck",
    15: "bus",
    16: "train",
    17: "motorcycle",
    18: "bicycle",
}

# LiDAR frame -> camera optical frame (x right, y down, z forward).
# This default matches what your current code does implicitly:
#   forward = -x_lidar, right = +y_lidar, up = +z_lidar
R_LIDAR_TO_CAM = np.array([
    [ 0, 1,  0],   # X_cam (right)   =  y_lidar
    [ 0, 0, -1],   # Y_cam (down)    = -z_lidar
    [-1, 0,  0],   # Z_cam (forward) = -x_lidar
], dtype=float)
T_LIDAR_TO_CAM = np.zeros(3)  # camera at the LiDAR origin; put the real offset here later

fields = [
    PointField(
        name="x",
        offset=0,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="y",
        offset=4,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="z",
        offset=8,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="r",
        offset=12,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="g",
        offset=16,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="b",
        offset=20,
        datatype=PointField.FLOAT32,
        count=1,
    ),
    PointField(
        name="label",
        offset=24,
        datatype=PointField.UINT32,
        count=1,
    ),
]


class Coloring(Node):

    def __init__(self):
        # Initialize node class
        super(Coloring, self).__init__("coloring")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()
        self.declare_parameter('camera', 0)
        self.camera = str(self.get_parameter('camera').value)
        self.camera_idx = int(self.camera)

        # Set the  topic 
        self.get_logger().info(f'Reading from: ({SUB_TOPIC[0].format(i = self.camera)})') 
        self.get_logger().info(f'Publishing to: ({PUB_TOPIC.format(i = self.camera)})\n') 

        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(
            msg_type=PUB_MSG, 
            topic=PUB_TOPIC.format(i = self.camera),
            qos_profile=10
        )
        self.subscriber_mask = self.create_subscription(
            msg_type=SUB_MSG[0],
            topic=SUB_TOPIC[0].format(i = self.camera), 
            callback = self.accumulate_masks,
            qos_profile = 10
        )
        self.subscriber_lidar = self.create_subscription(
            msg_type = SUB_MSG[1],
            topic = SUB_TOPIC[1], 
            callback = self.accumulate_lidars,
            qos_profile = 10
        )
        self.mask_buffer: list[tuple[float, np.ndarray]] = []
        self.lidar_candidates: list[tuple[float, np.ndarray]] = []
        with open(os.path.join(get_package_share_directory('lidar'), 'sensor.yaml'), "r") as f:            
            data = load(f, Loader=Loader)
        self.sensor_data = data
        self.width = self.sensor_data["sensor"]["cameras"][self.camera_idx]["image_width"]
        self.height = self.sensor_data["sensor"]["cameras"][self.camera_idx]["image_height"]
        self.T_base_lidar = self.make_transform(
            translation=self.sensor_data["sensor"]["T_base_lidar_t_xyz_q_xyzw"][:3],
            quaternion=self.sensor_data["sensor"]["T_base_lidar_t_xyz_q_xyzw"][-4:],
            # quaternion=np.array([0., 0., 0., 1.]),
        )
        self.T_cam_lidar = self.make_transform(
            translation=self.sensor_data["sensor"]["cameras"][self.camera_idx]["T_cam_lidar_t_xyz_q_xyzw"][:3],
            quaternion=self.sensor_data["sensor"]["cameras"][self.camera_idx]["T_cam_lidar_t_xyz_q_xyzw"][-4:],
        )
        self.intrinsics = self.sensor_data["sensor"]["cameras"][self.camera_idx]["intrinsics"]
        self.extra_params = self.sensor_data["sensor"]["cameras"][self.camera_idx]["extra_params"]

        self.gt_values = {}
        self.initial_bias_t = np.array([0., 0., 0.])
        self.initial_bias_q = np.array([0., 0., 0., 0.])
        # with open("/home/developer/ros2_ws/src/lidar/lidar/gt-tum.txt", "r") as f:
        with open(os.path.join(get_package_share_directory('lidar'), 'gt-tum.txt'), "r") as f:
            for i, line in enumerate(f.readlines()):
                values = list(map(float, line.strip().split(" ")))
                if i == 0:
                    self.gt_values["timestamp"] = [values[0]]
                    self.gt_values["t"] = [np.array(values[1:4])]
                    self.initial_bias_t = np.array(values[1:4])
                    self.gt_values["q"] = [np.array(values[4:])]
                    self.initial_bias_q = np.array(values[4:])
                else:
                    self.gt_values["timestamp"].append(values[0])
                    self.gt_values["t"].append(np.array(values[1:4]))
                    self.gt_values["q"].append(np.array(values[4:]))

        self.accumulated_points = {
            "points": [],
            "colors": [],
            "labels": [],
        }
        
    def accumulate_lidars(self, msg: PointCloud2):
        """  
            Function aimed to populate img
            buffer

            Params:
                msg(ImgBytes):
                    The buffered img
        
        """

        points = point_cloud2.read_points(
            msg,
            field_names=["x", "y", "z"],
            skip_nans=True,
        )
        xyz = np.column_stack((
            points["x"],
            points["y"],
            points["z"],
        ))
        print(xyz.shape)
        nanosec = msg.header.stamp.nanosec
        sec = msg.header.stamp.sec
        timestamp = sec + (nanosec * 1e-9)
        self.lidar_candidates.append((timestamp, xyz))
        while len(self.mask_buffer) < 1:
            return

        best = (-1, -1)
        best_diff = float("inf")
        for i, (mask_stamp, _) in enumerate(self.mask_buffer):
            for j, (lidar_stamp, _) in enumerate(self.lidar_candidates):
                if abs(mask_stamp - lidar_stamp) < best_diff:  # greedy selection, we keep the closest association no matter which one came first
                    best_diff = abs(mask_stamp - lidar_stamp)
                    best = (i, j)
        masks = self.mask_buffer[best[0]][1]
        points = self.lidar_candidates[best[1]][1]
        t = self.lidar_candidates[best[1]][0]
        # t = self.mask_buffer[best[0]][0]
        gt_idx = np.argmin(abs(np.array(self.gt_values["timestamp"]) - t))
        T_world_base = self.make_transform(
            translation=self.gt_values["t"][gt_idx] - self.initial_bias_t,
            # translation=np.array([0., 0., 0.]),
            quaternion=self.gt_values["q"][gt_idx],
            # quaternion=np.array([0., 0., 0., 1.]),
        )
        T_world_lidar = T_world_base @ self.T_base_lidar
        # T_world_lidar = T_world_base.copy()
        # T_world_lidar = self.T_base_lidar.copy()

        u, v, depth, idx = self.project_to_image(points)

        # u: coordenadas (floats) en x (anchura) en el espacio de la imagen para todos los puntos del lidar
        # v: coordenadas (floats) en y (altura) en el espacio de la imagen para todos los puntos del lidar
        # idx: el indice del punto (entre 0 y el número de puntos del lidar) que se ha proyectado a un pixel con coordenadas (u_i, v_j)
        # idx[0] -> u[0], v[0]
        # idx[0] <- u[0], v[0]
        # idx[1] -> u[1], v[1]
        # idx[1] <- u[1], v[1]
        #
        # len(idx) = puntos del lidar idx[?] -> el punto que originó el pixel que se encuentra en 200, 400
        # u = puntos del lidar (indice: ?)
        # v = puntos del lidar (indice: ?)
        #
        # 1080, 1440: 0
        # 200, 400: 1
        # i = puntos del lidar que están en el banco (lista) (valor: 200) (indice: 10) (i[10]: 200)
        # j = puntos del lidar que están en el banco (lista) (valor: 400) (indice: 10) (j[10]: 400)
        # u, v -> i, j
        # i = 200
        # indice = i.index(200)
        # j = 400

        cam_image = np.zeros((self.height, self.width))
        cam_image[v.astype(int), u.astype(int)] = 1.  # los puntos 3d del lidar projectados a pixeles, una imagen
        int_u, int_v = u.astype(int), v.astype(int)
        unique_classes = np.unique(masks)
        for value in unique_classes:
            mask = masks == value
            i, j = np.where(np.logical_and(mask, cam_image))
            # i: coordenadas en y (altura) en el espacio de la imagen para los pixeles que están en el banco
            # j: coordenadas en x (anchura) en el espacio de la imagen para los pixeles que están en el banco
            indices = []
            for x, y in zip(i, j):
                point_indices = np.where(np.logical_and(int_v == x, int_u == y))[0]  # los indices dentro de u y v
                indices.append(point_indices)

            if len(indices) == 0:
                continue
            indices = np.hstack(indices)
            # idx[indices]  # los indices de los puntos que han dado lugar a pixeles que se encuentran en la mascara del banco
            interest_points = points[idx[indices]]  # los puntos del banco (3D)
            interest_points = (
                interest_points @ T_world_lidar[:3, :3].T
                + T_world_lidar[:3, 3]
            )
            interest_points = self.apply_rotation(interest_points, -34)
            interest_points = self.rotate_along_y(interest_points, -8)
            [self.accumulated_points["points"].append(p) for p in interest_points]
            [self.accumulated_points["colors"].append(semantic_colors[int(value)]) for _ in interest_points]
            [self.accumulated_points["labels"].append(int(value)) for _ in interest_points]

        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = "odom"
        message = point_cloud2.create_cloud(
            header,
            fields,
            [(
                p[0],
                p[1],
                p[2],
                self.accumulated_points["colors"][i][0],
                self.accumulated_points["colors"][i][1],
                self.accumulated_points["colors"][i][2],
                self.accumulated_points["labels"][i],
             ) for i, p in enumerate(self.accumulated_points["points"])
            ],
        )
        del self.lidar_candidates[best[1]]
        del self.mask_buffer[best[0]]
        self.publisher_.publish(message)

        # import code; code.interact(local=locals())

    @staticmethod
    def make_transform(translation: np.ndarray, quaternion: np.ndarray):
        T = np.eye(4)
        T[:3, :3] = Rotation.from_quat(quaternion).as_matrix()
        T[:3, 3] = translation
        return T

    def project_to_image(self, points: np.ndarray):
        # Transform LiDAR points into camera coordinates.
        cam = (
            points @ self.T_cam_lidar[:3, :3].T
            + self.T_cam_lidar[:3, 3]
        )

        # Only retain points in front of the camera.
        in_front = cam[:, 2] > 0.1
        idx = np.flatnonzero(in_front)
        cam = cam[in_front]

        # Retrieve calibrated camera parameters.
        fx, fy, cx, cy = self.intrinsics
        k1, k2, k3, k4 = self.extra_params

        K = np.array([
            [fx, 0, cx],
            [0, fy, cy],
            [0, 0, 1]
        ], dtype=np.float64)

        D = np.array([k1, k2, k3, k4], dtype=np.float64)

        # OpenCV fisheye projection.
        points_3d = cam.reshape(-1, 1, 3).astype(np.float64)

        rvec = np.zeros((3, 1))
        tvec = np.zeros((3, 1))

        projected, _ = cv2.fisheye.projectPoints(
            points_3d,
            rvec,
            tvec,
            K,
            D
        )

        projected = projected.reshape(-1, 2)

        u = projected[:, 0]
        v = projected[:, 1]

        # Discard points outside the image.
        inside = (
            (u >= 0) & (u < self.width) &
            (v >= 0) & (v < self.height)
        )

        return (
            u[inside],
            v[inside],
            cam[inside, 2],
            idx[inside]
        )

    def get_fov_points(self, points: np.ndarray, cam_fov_h: float, cam_fov_v: float):
        in_front = points[:, 0] > 0

        h_angles = np.degrees(np.arctan2(points[:, 0], points[:, 1]))
        v_angles = np.degrees(np.arctan2(points[:, 2], points[:, 0]))
        hfov = np.logical_and(np.logical_and(h_angles > 90 - (cam_fov_h / 2), h_angles < 90 + (cam_fov_h / 2)), in_front)
        vfov = np.logical_and(np.logical_and(v_angles < (cam_fov_v / 2), v_angles > -(cam_fov_v / 2)), in_front)
        return hfov, vfov

    def plot_h_fovs(self, points: np.ndarray):

        points_2d, d = self.sphere_to_2d(points)
        fig = plt.figure(figsize=(12, 8))
        scat = plt.scatter(points_2d[:, 0], points_2d[:, 1], c=d, s=1, cmap="viridis")
        plt.xlabel("Azimuth (radians)")
        plt.ylabel("Elevation (radians)")
        plt.title("LiDAR Spherical Projection with h-fov of 180º")
        plt.colorbar(label="Distance")
        plt.xlim(-np.pi, np.pi)
        plt.ylim(-np.pi / 2, np.pi / 2)

        fig.subplots_adjust(bottom=0.1)
        slider_ax = fig.add_axes((0.1, 0.1, 0.65, 0.03))
        slider = Slider(ax=slider_ax, label="FOV", valmin=0, valmax=180, valinit=180, dragging=True, valstep=1)

        def update(val):
            hfov, _ = self.get_fov_points(points, slider.val, 90)
            points_2d, d = self.sphere_to_2d(points[hfov])
            scat.set_offsets(points_2d)
            scat.set_array(d)
            plt.title(f"LiDAR Spherical Projection with h-fov of {int(slider.val)}º")
            fig.canvas.draw_idle()

        slider.on_changed(update)
        plt.show()

    def plot_v_fovs(self, points: np.ndarray):

        points_2d, d = self.sphere_to_2d(points)
        fig = plt.figure(figsize=(12, 8))
        scat = plt.scatter(points_2d[:, 0], points_2d[:, 1], c=d, s=1, cmap="viridis")
        plt.xlabel("Azimuth (radians)")
        plt.ylabel("Elevation (radians)")
        plt.title("LiDAR Spherical Projection with v-fov of 180º")
        plt.colorbar(label="Distance")
        plt.xlim(-np.pi, np.pi)
        plt.ylim(-np.pi / 2, np.pi / 2)

        fig.subplots_adjust(bottom=0.1)
        slider_ax = fig.add_axes((0.1, 0.1, 0.65, 0.03))
        slider = Slider(ax=slider_ax, label="FOV", valmin=0, valmax=180, valinit=180, dragging=True, valstep=1)

        def update(val):
            _, vfov = self.get_fov_points(points, 90, slider.val)
            points_2d, d = self.sphere_to_2d(points[vfov])
            scat.set_offsets(points_2d)
            scat.set_array(d)
            plt.title(f"LiDAR Spherical Projection with v-fov of {int(slider.val)}º")
            fig.canvas.draw_idle()

        slider.on_changed(update)
        plt.show()
        
    def accumulate_masks(self, msg: ImgSemSeg) -> None:
        """  
            Function aimed to color and image
            using its mask
            
            Params:
                msg(ImgSegMask):
                    The mask for a given img 
        """

        masks = np.frombuffer(msg.mask, dtype=msg.dtype).reshape(msg.rows, msg.cols)
        self.mask_buffer.append((
            (msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9),
            masks,
        ))

    @staticmethod
    def sphere_to_2d(points: np.ndarray):
        """
            Function that transforms a collection of points in a 3D space around a center into a 2D plane.
            Performs a equirectangular projection.

            Params:
                points(np.ndarray)
                    The collection of 3D points
        """

        assert len(points.shape) == 2 and points.shape[1] == 3, "The given array needs to be a collection of 3 dimensional points"
        x = points[:, 0]
        y = points[:, 1]
        z = points[:, 2]
        ranges = np.sqrt(x ** 2 + y ** 2 + z ** 2)  # the distances from the points to the sensor
        azimuth = np.arctan2(y, x)  # The horizontal angle of the points around the sensor
        elevation = np.arctan2(z, np.sqrt(x ** 2 + y ** 2))  # the vertical angle of the points around the sensor
        return np.column_stack([azimuth, elevation]), ranges

    @staticmethod
    def apply_rotation(points: np.ndarray, angle: float):
        angle = np.radians(angle)
        rot = np.array([
            [np.cos(angle), -np.sin(angle), 0],
            [np.sin(angle), np.cos(angle), 0],
            [0, 0, 1]
        ])

        return points @ rot.T

    @staticmethod
    def rotate_along_x(points: np.ndarray, theta: float):
        theta = np.radians(theta)
        R = np.array([
            [1,             0,              0],
            [0, np.cos(theta), -np.sin(theta)],
            [0, np.sin(theta),  np.cos(theta)],
        ])
        return points @ R.T

    @staticmethod
    def rotate_along_y(points: np.ndarray, theta: float):
        theta = np.radians(theta)
        R = np.array([
            [ np.cos(theta), 0, np.sin(theta)],
            [             0, 1,             0],
            [-np.sin(theta), 0, np.cos(theta)],
        ])
        return points @ R.T

    @staticmethod
    def rotate_along_z(points: np.ndarray, theta: float):
        theta = np.radians(theta)
        R = np.array([
            [np.cos(theta), -np.sin(theta), 0],
            [np.sin(theta),  np.cos(theta), 0],
            [            0,              0, 1],
        ])
        return points @ R.T

    @staticmethod
    def plot_3d(points: np.ndarray, **kwargs):
        fig = plt.figure()
        ax = fig.add_subplot(projection="3d")
        ax.scatter(points[:, 0], points[:, 1], points[:, 2], **kwargs)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")
        plt.show()

    @staticmethod
    def plot_2d_scans(points: np.ndarray, d: np.ndarray):
        plt.figure(figsize=(12, 8))
        plt.scatter(points[:, 0], points[:, 1], c=d, s=1, cmap="viridis")
        plt.xlabel("Azimuth (radians)")
        plt.ylabel("Elevation (radians)")
        plt.title("LiDAR Spherical Projection")
        plt.colorbar(label="Distance")
        plt.xlim(-np.pi, np.pi)
        plt.ylim(-np.pi / 2, np.pi / 2)
        plt.show()

    def plot_as_image(self, points: np.ndarray, width: int, height: int):
        points_2d, distances = self.sphere_to_2d(points)
        azimuth = points_2d[:, 0]
        elevation = points_2d[:, 1]
        col = ((azimuth + np.pi) / (2 * np.pi) * width).astype(int)
        row = ((np.pi / 2 - elevation) / np.pi * height).astype(int)
        col = np.clip(col, 0, width - 1)
        row = np.clip(row, 0, height - 1)
        range_image = np.full((height, width), np.inf)
        np.minimum.at(range_image, (row, col), distances)

        plt.figure(figsize=(14, 4))
        plt.imshow(range_image, cmap="viridis")
        plt.colorbar(label="Distance")
        plt.xlabel("Azimuth")
        plt.ylabel("Elevation")
        plt.title("LiDAR Range Image")
        plt.show()

    def plot_cam_projected(self, u: np.ndarray, v: np.ndarray):
        cam_image = np.zeros((self.height, self.width))
        cam_image[v.astype(int), u.astype(int)] = 1.

        plt.figure(figsize=(14, 4))
        plt.imshow(cam_image, cmap="gray")
        plt.title("cam-projected LiDAR points")
        plt.show()

    def plot_as_image_with_rotation(self, points: np.ndarray, width: int, height: int):

        def transform(p: np.ndarray):
            points_2d, distances = self.sphere_to_2d(p)
            azimuth = points_2d[:, 0]
            elevation = points_2d[:, 1]
            col = ((azimuth + np.pi) / (2 * np.pi) * width).astype(int)
            row = ((np.pi / 2 - elevation) / np.pi * height).astype(int)
            col = np.clip(col, 0, width - 1)
            row = np.clip(row, 0, height - 1)
            range_image = np.full((height, width), np.inf)
            np.minimum.at(range_image, (row, col), distances)
            return range_image

        fig = plt.figure(figsize=(24, 20))
        im = plt.imshow(transform(points), cmap="viridis")
        plt.colorbar(label="Distance")
        plt.xlabel("Azimuth")
        plt.ylabel("Elevation")
        plt.title("LiDAR Range Image at angle 0º")

        fig.subplots_adjust(bottom=0.1)
        slider_ax = fig.add_axes((0.1, 0.1, 0.65, 0.03))
        slider = Slider(ax=slider_ax, label="Angle", valmin=-180, valmax=179, valinit=0, dragging=True, valstep=1)

        def update(val):
            new_points = self.apply_rotation(points, slider.val)
            im.set_data(transform(new_points))
            plt.title(f"LiDAR Range Image at angle {int(slider.val)}º")
            fig.canvas.draw_idle()

        slider.on_changed(update)
        plt.show()

    @staticmethod
    def plot_masks(masks: np.ndarray):
        n = masks.shape[0]

        fig, ax = plt.subplots(n, 1, figsize=(24, 20))
        for i in range(n):
            if n > 1:
                ax[i].imshow(masks[i], cmap="gray")
                ax[i].axis(False)
            else:
                ax.imshow(masks[i], cmap="gray")
                ax.axis(False)
        plt.show()
 
def main(args:object = None)->None:
    """ 
        Function aimed to work as the entrypoint
        
        Params:
            args(object):
                The rclpy initialization args
        
        Returns:
            None:
                No value is returned
    
    """
    rclpy.init(args = args)
    coloring = Coloring()
    rclpy.spin(coloring)
    coloring.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    # Set the entry point for the file
    main()
