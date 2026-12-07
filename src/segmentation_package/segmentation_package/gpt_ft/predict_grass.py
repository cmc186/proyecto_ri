from ultralytics import YOLO

model = YOLO(
    "runs/oxford_grass/weights/best.pt"
)

results = model.predict(
    source="dataset_grass/raw_images",
    imgsz=640,
    device=0,
    save=True
)

print("Predicciones terminadas")
