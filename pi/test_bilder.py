#!/usr/bin/env python3
"""
Kjører shape_detection.detect() på mange bilder og lager rapport.

Eksempel:

python3 test_bilder.py "yolo_bilder/*.jpg"

python3 test_bilder.py "yolo_bilder/*.jpg" --ingen-crop
"""

import argparse
import csv
import glob
from pathlib import Path

import cv2

import shape_detection


def skarphet(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "monster",
        help='Filmønster, f.eks. "yolo_bilder/*.jpg"'
    )
    ap.add_argument(
        "--ingen-crop",
        action="store_true",
        help="Analyser hele bildet i stedet for CROP-utsnittet"
    )
    args = ap.parse_args()

    if args.ingen_crop:
        shape_detection.CROP = None

    filer = sorted(
        f for f in glob.glob(args.monster)
        if "_resultat" not in f and "_maske" not in f
    )

    if not filer:
        raise SystemExit("Fant ingen bilder")

    utmappe = Path(filer[0]).parent / "resultat"
    utmappe.mkdir(exist_ok=True)

    csv_fil = utmappe / "opencv_resultater.csv"

    korrekt = 0
    totalt = 0

    print()
    print("===== OpenCV test =====")
    print()

    with open(csv_fil, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        writer.writerow([
            "filnavn",
            "forventet",
            "objekter_funnet",
            "former_funnet",
            "treff",
            "skarphet"
        ])

        for fil in filer:

            img = cv2.imread(fil)

            if img is None:
                print(f"Kunne ikke lese {fil}")
                continue

            out, mask, results = shape_detection.detect(img)

            stem = Path(fil).stem

            cv2.imwrite(
                str(utmappe / f"{stem}_resultat.png"),
                out
            )

            cv2.imwrite(
                str(utmappe / f"{stem}_maske.png"),
                mask
            )

            forventet = stem.split("_")[0]

            former = [r["form"] for r in results]

            treff = forventet in former

            if treff:
                korrekt += 1

            totalt += 1

            writer.writerow([
                Path(fil).name,
                forventet,
                len(results),
                ";".join(former),
                "JA" if treff else "NEI",
                round(skarphet(img), 1)
            ])

            print("=" * 70)
            print(f"Bilde      : {Path(fil).name}")
            print(f"Forventet  : {forventet}")
            print(f"Funnet     : {former if former else 'ingen'}")
            print(f"Treff      : {'JA' if treff else 'NEI'}")

    print()
    print("=" * 70)
    print(f"Korrekte bilder : {korrekt}")
    print(f"Totalt bilder   : {totalt}")

    if totalt > 0:
        print(f"Treffprosent    : {100 * korrekt / totalt:.1f}%")

    print()
    print(f"CSV lagret i: {csv_fil}")
    print(f"Resultatbilder lagret i: {utmappe}")


if __name__ == "__main__":
    main()
