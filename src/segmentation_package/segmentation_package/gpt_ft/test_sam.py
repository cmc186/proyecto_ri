import torch
import cv2
import numpy as np
import matplotlib.pyplot as plt

from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor


# ==========================================
# CONFIGURACIÓN
# ==========================================

IMAGE_PATH = "/home/carlos/cuarto/ri/ros2_ws/proyecto_ri/src/segmentation_package/segmentation_package/img_test/config4/pic1.png"
CHECKPOINT = "/home/carlos/cuarto/ri/ros2_ws/proyecto_ri/src/segmentation_package/segmentation_package/sam2/checkpoints/sam2.1_hiera_small.pt"
MODEL_CONFIG = "configs/sam2.1/sam2.1_hiera_s.yaml"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


# ==========================================
# CARGAR MODELO
# ==========================================

print(f"Dispositivo: {DEVICE}")

sam_model = build_sam2(
    MODEL_CONFIG,
    CHECKPOINT,
    device=DEVICE
)

predictor = SAM2ImagePredictor(sam_model)


# ==========================================
# CARGAR IMAGEN
# ==========================================

image = cv2.imread(IMAGE_PATH)

if image is None:
    raise FileNotFoundError(f"No se encuentra: {IMAGE_PATH}")

image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

predictor.set_image(image)

print("Imagen cargada correctamente.")


# ==========================================
# VISUALIZACIÓN INTERACTIVA
# ==========================================

points = []
labels = []

fig, ax = plt.subplots(figsize=(14, 9))

ax.imshow(image)
ax.set_title(
    "Click izquierdo: incluir región | "
    "Click derecho: excluir región"
)

ax.axis("off")


def predict_and_draw():

    if len(points) == 0:
        return

    masks, scores, logits = predictor.predict(
        point_coords=np.array(points),
        point_labels=np.array(labels),
        multimask_output=True
    )

    ax.clear()
    ax.imshow(image)

    # Mostrar puntos seleccionados
    for point, label in zip(points, labels):

        color = "lime" if label == 1 else "red"

        ax.scatter(
            point[0],
            point[1],
            color=color,
            s=100,
            edgecolors="white"
        )

    # Mostrar las tres máscaras candidatas
    colors = [
        (1, 0, 0),
        (0, 1, 0),
        (0, 0.5, 1)
    ]

    for i, mask in enumerate(masks):

        overlay = np.zeros(
            (*mask.shape, 4),
            dtype=np.float32
        )

        overlay[..., :3] = colors[i]
        overlay[..., 3] = mask * 0.45

        ax.imshow(overlay)

    ax.set_title(
        "Máscaras candidatas: "
        + " | ".join(
            f"{s:.3f}" for s in scores
        )
    )

    ax.axis("off")
    fig.canvas.draw_idle()


def onclick(event):

    if event.inaxes != ax:
        return

    if event.button == 1:
        label = 1

    elif event.button == 3:
        label = 0

    else:
        return

    points.append([event.xdata, event.ydata])
    labels.append(label)

    predict_and_draw()


fig.canvas.mpl_connect("button_press_event", onclick)

plt.show()
