from ultralytics import YOLO

model = YOLO("yolo26n-sem.pt")

results = model.train(
    data="dataset_grass/grass.yaml",
    epochs=100,
    imgsz=640,
    batch=1,
    device=0,
    workers=4,
    patience=20,
    amp=True,
    project="runs",
    name="oxford_grass"
)

print("Entrenamiento terminado")
