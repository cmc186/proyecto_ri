from pathlib import Path
import random
import shutil

import cv2
import yaml
import numpy as np


ROOT = Path(__file__).resolve().parent

IMAGE_DIR = ROOT / "dataset_grass/raw_images"
MASK_DIR = ROOT / "dataset_grass/annotations"

OUTPUT_DIR = ROOT / "dataset_grass"

random.seed(42)

pairs = []

for image_path in IMAGE_DIR.iterdir():

    if image_path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        continue

    mask_path = MASK_DIR / f"{image_path.stem}.png"

    if not mask_path.exists():
        continue

    image = cv2.imread(str(image_path))
    mask = cv2.imread(str(mask_path), cv2.IMREAD_UNCHANGED)

    if image is None or mask is None:
        continue

    if mask.ndim != 2 or image.shape[:2] != mask.shape:
        continue

    if not set(np.unique(mask)).issubset({0, 1}):
        continue

    pairs.append((image_path, mask_path))


if len(pairs) < 5:
    raise RuntimeError("Necesitas al menos cinco parejas válidas")


random.shuffle(pairs)

n_val = max(1, int(len(pairs) * 0.2))

splits = {
    "val": pairs[:n_val],
    "train": pairs[n_val:]
}


for split, split_pairs in splits.items():

    image_out = OUTPUT_DIR / "images" / split
    mask_out = OUTPUT_DIR / "masks" / split

    image_out.mkdir(parents=True, exist_ok=True)
    mask_out.mkdir(parents=True, exist_ok=True)

    for image_path, mask_path in split_pairs:

        shutil.copy2(image_path, image_out / image_path.name)
        shutil.copy2(mask_path, mask_out / mask_path.name)


config = {
    "path": str(OUTPUT_DIR.resolve()),
    "train": "images/train",
    "val": "images/val",
    "masks_dir": "masks",
    "names": {
        0: "background",
        1: "grass"
    }
}

with open(OUTPUT_DIR / "grass.yaml", "w") as f:
    yaml.safe_dump(config, f, sort_keys=False)


print("Dataset preparado")
print("Train:", len(splits["train"]))
print("Val:", len(splits["val"]))
