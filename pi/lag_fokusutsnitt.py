import sys
from pathlib import Path
import cv2

# Bruk: python lag_fokusutsnitt.py <fokus4> <fokus12> <fokus40>
filer = [Path(f) for f in sys.argv[1:]]
bilder = []
for f in filer:
    b = cv2.imread(str(f))
    if b is None:
        sys.exit(f"Fant ikke eller kunne ikke lese: {f}")
    bilder.append(b)

x, y, w, h = cv2.selectROI("Marker figuren og trykk Enter", bilder[1], showCrosshair=False)
cv2.destroyAllWindows()
if w == 0 or h == 0:
    sys.exit("Ingen utsnitt valgt. Dra en firkant og trykk Enter.")

for f, b in zip(filer, bilder):
    ut = f.with_name(f.stem + "_utsnitt.png")
    cv2.imwrite(str(ut), b[y:y+h, x:x+w])
    print("Lagret:", ut)