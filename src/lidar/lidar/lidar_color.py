# Define basic imports 
from sensor_msgs.msg import Image, PointCloud2
from scipy.spatial.transform import Rotation
from sensor_msgs_py import point_cloud2
from matplotlib.widgets import Slider
from data_msgs.msg import ImgSegMask, ImgSemSeg
import matplotlib.pyplot as plt
from yaml import load, Loader
from rclpy.node import Node
import numpy as np
import cv_bridge
import rclpy


# Define the topic to populate
PUB_TOPIC = 'colored_lidar'
# SUB_TOPIC = ['/mask_YOLO', '/hesai/pandar']
SUB_TOPIC = ["/sem_seg_YOLO_cam_0", "/hesai/pandar"]

# Define the msg types
PUB_MSG = Image
# SUB_MSG = [ImgSegMask, PointCloud2]
SUB_MSG = [ImgSemSeg, PointCloud2]


colors = [
    (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255),
    (0, 255, 255), (255, 128, 0), (128, 0, 255), (255, 192, 203), (128, 128, 128),
    (139, 0, 0), (0, 100, 0), (0, 0, 139), (255, 165, 0), (75, 0, 130),
    (220, 20, 60), (0, 128, 128), (128, 0, 0), (0, 128, 0), (0, 0, 128),
    (255, 99, 71), (255, 127, 80), (205, 92, 92), (240, 128, 128), (233, 150, 122),
    (250, 128, 114), (255, 160, 122), (255, 69, 0), (255, 140, 0), (255, 215, 0),
    (184, 134, 11), (218, 165, 32), (238, 232, 170), (189, 183, 107), (240, 230, 140),
    (154, 205, 50), (124, 252, 0), (127, 255, 0), (173, 255, 47), (85, 107, 47),
    (107, 142, 35), (0, 128, 0), (34, 139, 34), (0, 255, 127), (0, 250, 154),
    (144, 238, 144), (152, 251, 152), (143, 188, 143), (50, 205, 50), (0, 100, 0),
    (0, 139, 139), (32, 178, 170), (72, 209, 204), (64, 224, 208), (0, 206, 209),
    (95, 158, 160), (70, 130, 180), (100, 149, 237), (30, 144, 255), (0, 191, 255),
    (135, 206, 235), (135, 206, 250), (173, 216, 230), (176, 224, 230), (176, 196, 222),
    (65, 105, 225), (0, 0, 205), (25, 25, 112), (106, 90, 205), (123, 104, 238),
    (147, 112, 219), (138, 43, 226), (148, 0, 211), (153, 50, 204), (186, 85, 211),
    (221, 160, 221), (238, 130, 238), (255, 0, 255), (218, 112, 214), (199, 21, 133),
    (219, 112, 147), (255, 20, 147), (255, 105, 180), (255, 182, 193), (255, 192, 203),
    (210, 105, 30), (139, 69, 19), (160, 82, 45), (244, 164, 96), (210, 180, 140),
    (222, 184, 135), (245, 222, 179), (255, 228, 196), (255, 235, 205), (255, 248, 220),
    (255, 250, 205), (250, 250, 210), (255, 255, 224), (245, 245, 220), (245, 245, 245)
]

# LiDAR frame -> camera optical frame (x right, y down, z forward).
# This default matches what your current code does implicitly:
#   forward = -x_lidar, right = +y_lidar, up = +z_lidar
R_LIDAR_TO_CAM = np.array([
    [ 0, 1,  0],   # X_cam (right)   =  y_lidar
    [ 0, 0, -1],   # Y_cam (down)    = -z_lidar
    [-1, 0,  0],   # Z_cam (forward) = -x_lidar
], dtype=float)
T_LIDAR_TO_CAM = np.zeros(3)  # camera at the LiDAR origin; put the real offset here later


class Coloring(Node):

    def __init__(self):
        # Initialize node class
        super(Coloring, self).__init__("coloring")

        # Define the bridge
        self.bridge = cv_bridge.CvBridge()

        # Set the  topic 
        self.get_logger().info(f'Reading from: ({SUB_TOPIC})') 
        self.get_logger().info(f'Publishing to: ({PUB_TOPIC})\n') 

        # CREATE THE PUBLISHER
        self.publisher_ = self.create_publisher(
            msg_type=PUB_MSG, 
            topic=PUB_TOPIC,
            qos_profile=10
        )
        self.subscriber_mask = self.create_subscription(
            msg_type=SUB_MSG[0],
            topic=SUB_TOPIC[0], 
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
        with open("/home/developer/ros2_ws/src/lidar/lidar/sensor.yaml", "r") as f:
            data = load(f, Loader=Loader)
        self.sensor_data = data
        self.width = self.sensor_data["sensor"]["cameras"][0]["image_width"]
        self.height = self.sensor_data["sensor"]["cameras"][0]["image_height"]
        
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
        times = point_cloud2.read_points(msg, field_names=["timestamp"], skip_nans=True)
        timestamp = np.mean(times["timestamp"])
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
        # a = np.ones_like(points)
        # a[:, 1] = -1
        # new_points = self.apply_rotation(points * a, 180)
        # hfov, vfov = self.get_fov_points(new_points, 126.0, 92.4)
        # cam_points = new_points[np.logical_and(hfov, vfov)]
        # cam_points[:, 1] += -np.min(cam_points[:, 1])
        # cam_points[:, 2] += -np.min(cam_points[:, 2])
        # cam_points[:, 1] /= np.max(cam_points[:, 1])
        # cam_points[:, 2] /= np.max(cam_points[:, 2])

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
        #
        # u, v -> i, j
        # i = 200
        # indice = i.index(200)
        # j = 400

        cam_image = np.zeros((self.height, self.width))
        cam_image[v.astype(int), u.astype(int)] = 1.  # los puntos 3d del lidar projectados a pixeles, una imagen
        int_u, int_v = u.astype(int), v.astype(int)
        masked_points = []
        import code; code.interact(local=locals())
        for mask in masks:
            i, j = np.where(np.logical_and(mask, cam_image))
            # i: coordenadas en y (altura) en el espacio de la imagen para los pixeles que están en el banco
            # j: coordenadas en x (anchura) en el espacio de la imagen para los pixeles que están en el banco
            indices = []
            for x, y in zip(i, j):
                point_indices = np.where(np.logical_and(int_v == x, int_u == y))[0]  # los indices dentro de u y v
                indices.append(point_indices)

            indices = np.hstack(indices)
            # idx[indices]  # los indices de los puntos que han dado lugar a pixeles que se encuentran en la mascara del banco
            interest_points = points[idx[indices]]  # los puntos del banco (3D)

        import code; code.interact(local=locals())

    def project_to_image(self, points: np.ndarray, fov_h: float = 126.0, fov_v: float = 92.4):
        """
        Pinhole projection of LiDAR points into the image, as seen from the LiDAR origin.

        Returns:
            u, v   : pixel coordinates (float) of the points that land inside the image
            depth  : distance along the camera's forward axis
            idx    : indices into `points` of those points (useful to color them)
        """
        cam = points @ R_LIDAR_TO_CAM.T + T_LIDAR_TO_CAM
        Z = cam[:, 2]

        # Intrinsics from the FOV (replace with the real K from sensor.yaml if you have it)
        fx = (self.width / 2) / np.tan(np.radians(fov_h / 2))
        fy = (self.height / 2) / np.tan(np.radians(fov_v / 2))
        cx, cy = self.width / 2, self.height / 2

        in_front = Z > 0.1                      # discard points behind / at the camera
        idx = np.flatnonzero(in_front)
        cam = cam[in_front]

        u = fx * cam[:, 0] / cam[:, 2] + cx
        v = fy * cam[:, 1] / cam[:, 2] + cy

        inside = (u >= 0) & (u < self.width) & (v >= 0) & (v < self.height)
        return u[inside], v[inside], cam[inside, 2], idx[inside]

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
            (msg.header.stamp.sec * (10 ** len(str(msg.header.stamp.nanosec))) + msg.header.stamp.nanosec) / (10 ** len(str(msg.header.stamp.nanosec))),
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

    def plot_cam_projected(self, points: np.ndarray):
        col = (points[:, 1] * self.width).astype(int)
        row = (points[:, 2] * self.height).astype(int)
        col = np.clip(col, 0, self.width - 1)
        row = np.clip(row, 0, self.height - 1)
        cam_image = np.zeros((self.height, self.width))
        cam_image[row, col] = 1.
        cam_image = cam_image[::-1, :]

        plt.figure(figsize=(14, 4))
        plt.imshow(cam_image, cmap="gray")
        plt.title("cam-projected LiDAR points")
        plt.show()

    def plot_cam_projected_claude(self, u: np.ndarray, v: np.ndarray):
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
