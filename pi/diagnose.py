#!/usr/bin/env python3
"""Lager en oversikt: original | maske (crop) | resultat (crop) | maske (hele) | resultat (hele).

  python3 diagnose.py testset/images kamera_venstre
  python3 diagnose.py testset/images skygge
"""
import glob
import sys
from pathlib import Path

import cv2
import numpy as np

import shape_detection

MAPPE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("testset/images")
MONSTER = sys.argv[2] if len(sys.argv) > 2 else "kamera_venstre"
ANTALL = 2   # bilder per figur
S = 256      # størrelse på hver rute


def rute(img, tekst):
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    img = cv2.resize(img, (S, S))
    cv2.putText(img, tekst, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
    return img


original_crop = shape_detection.CROP
rader = []
for figur in ["firkant", "sirkel", "trekant"]:
    filer = sorted(glob.glob(str(MAPPE / f"{figur}_{MONSTER}_*.jpg")))[:ANTALL]
    for f in filer:
        img = cv2.imread(f)
        if img is None:
            continue
        shape_detection.CROP = original_crop
        ut_c, maske_c, res_c = shape_detection.detect(img)
        shape_detection.CROP = None
        ut_n, maske_n, res_n = shape_detection.detect(img)
        navn_c = ",".join(r["form"] for r in res_c) or "ingenting"
        navn_n = ",".join(r["form"] for r in res_n) or "ingenting"
        print(f"{Path(f).name.split('.rf.')[0]}: crop -> {navn_c} | hele -> {navn_n}")
        rader.append(np.hstack([
            rute(img, f"{figur} (original)"),
            rute(maske_c, "maske, crop"),
            rute(ut_c, "crop: " + navn_c[:22]),
            rute(maske_n, "maske, hele"),
            rute(ut_n, "hele: " + navn_n[:22]),
        ]))
shape_detection.CROP = original_crop

if not rader:
    raise SystemExit("Fant ingen bilder med det mønsteret")
ark = np.vstack(rader)
ut = f"diagnose_{MONSTER}.jpg"
cv2.imwrite(ut, ark)
print("Lagret", ut)