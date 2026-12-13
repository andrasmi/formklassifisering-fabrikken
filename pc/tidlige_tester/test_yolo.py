from ultralytics import YOLO

model = YOLO(
    r"C:\Users\Andre\FRA_OneDrive\Skole\H26\prosjektoppgave\YOLO_2\runs\detect\shape_project\shape_yolo\weights\best.pt"
)

results = model(
    r"train\images\firkant_normal_001_jpg.rf.5e8af7610ff1847fe39746cde67359f0.jpg",
    save=True,
    conf=0.25
)

print(results)