from ultralytics import YOLO
from pathlib import Path

model = YOLO(
    r"C:\Users\Andre\FRA_OneDrive\Skole\H26\prosjektoppgave\YOLO_2\runs\detect\shape_project\shape_yolo\weights\best.pt"
)

bilder = Path("train/images")

for bilde in sorted(bilder.glob("*.jpg")):

    result = model(
        str(bilde),
        verbose=False
    )[0]

    print()
    print(bilde.name)

    if len(result.boxes) == 0:
        print("Ingen objekter funnet")
        continue

    for box in result.boxes:

        cls = int(box.cls[0])

        navn = model.names[cls]

        conf = float(box.conf[0])

        print(
            f"{navn} ({conf:.2f})"
        )