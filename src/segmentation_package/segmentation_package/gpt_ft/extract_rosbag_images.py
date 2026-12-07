from pathlib import Path

import rosbag2_py
import cv2
import numpy as np

from rclpy.serialization import deserialize_message
from sensor_msgs.msg import CompressedImage


# CONFIGURACIÓN

ROOT = Path(__file__).resolve().parent

BAG_PATH = Path(
    "/home/carlos/cuarto/ri/ros2_ws/proyecto_ri/dataset_related/1710255615_2024-03-12-15-00-16_0_blurred_filtered_compressed-001.db3"
)

TOPIC = "/alphasense_driver_ros/cam0/debayered/image/compressed"

OUTPUT_DIR = ROOT / "dataset_grass/raw_images"

FRAME_INTERVAL = 20

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ABRIR ROSBAG

reader = rosbag2_py.SequentialReader()

storage_options = rosbag2_py.StorageOptions(
    uri=str(BAG_PATH),
    storage_id="sqlite3"
)

converter_options = rosbag2_py.ConverterOptions("", "")

reader.open(storage_options, converter_options)


# COMPROBAR TOPIC

topics = reader.get_all_topics_and_types()

if TOPIC not in [topic.name for topic in topics]:
    raise RuntimeError(f"No existe el topic {TOPIC}")


# EXTRAER IMÁGENES

frame_count = 0
saved_count = 0

while reader.has_next():

    topic, data, timestamp = reader.read_next()

    if topic != TOPIC:
        continue

    if frame_count % FRAME_INTERVAL == 0:

        msg = deserialize_message(data, CompressedImage)

        image = cv2.imdecode(
            np.frombuffer(msg.data, dtype=np.uint8),
            cv2.IMREAD_COLOR
        )

        if image is not None:

            filename = f"frame_{saved_count:06d}.png"

            cv2.imwrite(
                str(OUTPUT_DIR / filename),
                image
            )

            saved_count += 1

    frame_count += 1

    if saved_count % 100 == 0 and saved_count > 0:
        print("Imágenes guardadas:", saved_count)


print("\nExtracción terminada")
print("Mensajes procesados:", frame_count)
print("Imágenes guardadas:", saved_count)
print("Directorio:", OUTPUT_DIR)
