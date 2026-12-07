from pathlib import Path

import cv2
import numpy as np
import torch
import matplotlib.pyplot as plt

from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor


ROOT = Path(__file__).resolve().parent

IMAGE_DIR = Path(
    "/home/carlos/cuarto/ri/ros2_ws/proyecto_ri/dataset_grass/raw_images"
)

OUTPUT_DIR = Path(
    "/home/carlos/cuarto/ri/ros2_ws/proyecto_ri/dataset_grass/annotations"
)

CHECKPOINT = ROOT / "sam2/checkpoints/sam2.1_hiera_small.pt"

CONFIG = "configs/sam2.1/sam2.1_hiera_s.yaml"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# CARGAR SAM 2

model = build_sam2(
    CONFIG,
    str(CHECKPOINT),
    device=DEVICE
)

predictor = SAM2ImagePredictor(model)


# ANOTAR IMAGEN

def annotate(image_path):

    image_bgr = cv2.imread(str(image_path))

    if image_bgr is None:
        return

    image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

    predictor.set_image(image)

    points = []
    labels = []

    masks = None
    scores = None

    selected = 0

    fig, ax = plt.subplots(figsize=(14, 9))

    def update():

        nonlocal masks, scores

        if not points:
            masks = None
            scores = None
            draw()
            return

        masks, scores, _ = predictor.predict(
            point_coords=np.array(points),
            point_labels=np.array(labels),
            multimask_output=True
        )

        draw()

    def draw():

        ax.clear()
        ax.imshow(image)

        if masks is not None:

            mask = masks[selected]

            overlay = np.zeros(
                (*mask.shape, 4),
                dtype=np.float32
            )

            overlay[..., 1] = 1
            overlay[..., 3] = mask.astype(float) * 0.45

            ax.imshow(overlay)

            ax.set_title(
                f"Máscara {selected + 1} | "
                f"Score: {scores[selected]:.3f}"
            )

        else:
            ax.set_title(
                "Izquierdo: césped | Derecho: no césped"
            )

        for point, label in zip(points, labels):

            color = "lime" if label == 1 else "red"

            ax.scatter(
                point[0],
                point[1],
                c=color,
                s=80
            )

        ax.axis("off")
        
        fig.canvas.draw_idle()

    def on_click(event):

        if event.inaxes != ax:
            return

        if event.button not in (1, 3):
            return

        points.append([event.xdata, event.ydata])

        labels.append(1 if event.button == 1 else 0)

        update()

    def on_key(event):

        nonlocal selected

        if event.key in ("1", "2", "3"):

            selected = int(event.key) - 1

            if masks is not None:
                draw()

        elif event.key == "r":

            points.clear()
            labels.clear()
            update()

        elif event.key == "s":

            if masks is None:
                print("No hay máscara para guardar")
                return

            # 0 = fondo
            # 1 = césped
            output = (masks[selected] > 0).astype(np.uint8)

            output_path = OUTPUT_DIR / f"{image_path.stem}.png"

            cv2.imwrite(str(output_path), output)

            print("Guardada:", output_path)

            plt.close(fig)

        elif event.key in ("n", "q"):

            plt.close(fig)

    fig.canvas.mpl_connect("button_press_event", on_click)
    plt.rcParams["keymap.save"] = []
    fig.canvas.mpl_connect("key_press_event", on_key)

    draw()
    plt.show()


# PROCESAR IMÁGENES

image_paths = sorted(
    p for p in IMAGE_DIR.iterdir()
    if p.suffix.lower() in {".png", ".jpg", ".jpeg"}
)

for image_path in image_paths:

    output_path = OUTPUT_DIR / f"{image_path.stem}.png"

    if output_path.exists():
        continue

    print("Anotando:", image_path.name)

    annotate(image_path)

print("Anotaciones terminadas")
