import sys
from pathlib import Path
import cv2

# Bruk: python3 lag_gratone.py <bildefil>
inn = Path(sys.argv[1])
bilde = cv2.imread(str(inn))
if bilde is None:
    sys.exit(f"Fant ikke bildet: {inn}")

# Samme steg som i shape_detection.py
gra = cv2.cvtColor(bilde, cv2.COLOR_BGR2GRAY)
gra = cv2.GaussianBlur(gra, (5, 5), 0)

ut = inn.with_name(inn.stem + "_gra.png")
cv2.imwrite(str(ut), gra)
print("Lagret:", ut)