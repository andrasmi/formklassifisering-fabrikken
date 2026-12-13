from ultralytics import YOLO
from pathlib import Path

model = YOLO(
    r"C:\Users\Andre\FRA_OneDrive\Skole\H26\prosjektoppgave\YOLO_2\runs\detect\shape_project\shape_yolo\weights\best.pt"
)

bilder = Path("train/images")

korrekt = 0
feil = 0

for bilde in sorted(bilder.glob("*.jpg")):

    forventet = bilde.name.lower()

    if "firkant" in forventet:
        forventet = "Firkant"

    elif "trekant" in forventet:
        forventet = "Trekant"

    elif "sirkel" in forventet:
        forventet = "Sirkel"

    else:
        continue

    result = model(str(bilde), verbose=False)[0]

    if len(result.boxes) == 0:
        feil += 1
        print(f"FEIL: {bilde.name} -> ingen funn")
        continue

    cls = int(result.boxes[0].cls[0])
    funnet = model.names[cls]

    if funnet == forventet:
        korrekt += 1
    else:
        feil += 1
        print(
            f"FEIL: {bilde.name}"
            f" Forventet={forventet}"
            f" Funnet={funnet}"
        )

totalt = korrekt + feil

print()
print("=" * 50)
print(f"Korrekte: {korrekt}")
print(f"Feil: {feil}")
print(f"Totalt: {totalt}")
print(f"Nøyaktighet: {100*korrekt/totalt:.2f}%")