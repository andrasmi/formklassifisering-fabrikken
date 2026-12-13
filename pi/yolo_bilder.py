#!/usr/bin/env python3

"""
Tar bildeserier med USB-kameraet til YOLO-datasettet (forsøk 3).

Bildene lagres i yolo_bilder/ som <figur>_<scenario>_NNN.jpg, og figur og
scenario føres i yolo_bilder/metadata.csv.

Figurer:    sirkel, trekant, firkant, svart_sirkel
Scenarioer: normal, redusert_lys, skygge, kamera_venstre, kamera_hoyre,
            kamera_rotasjon

Datasettet i forstudien har ti bilder per figur og scenario. Den svarte
sirkelen (svart_sirkel) er tatt som et eget, vanskelig tilfelle.

Eksempler:
    python3 yolo_bilder.py --figur trekant --scenario normal
    python3 yolo_bilder.py --figur firkant --scenario skygge -n 20
"""



import argparse
import csv
import cv2
from pathlib import Path

DEVICE = "/dev/video0"

BREDDE = 1280
HOYDE = 720

MAPPE = Path("yolo_bilder")
CSV_FIL = MAPPE / "metadata.csv"

ANTALL_STANDARD = 10


def neste_nummer(figur, scenario):
    filer = sorted(MAPPE.glob(f"{figur}_{scenario}_*.jpg"))

    if not filer:
        return 1

    siste = filer[-1].stem
    nr = int(siste.split("_")[-1])

    return nr + 1


def legg_til_metadata(filnavn, figur, scenario):
    ny_fil = not CSV_FIL.exists()

    with open(CSV_FIL, "a", newline="") as f:
        writer = csv.writer(f)

        if ny_fil:
            writer.writerow(["filnavn", "figur", "scenario"])

        writer.writerow([filnavn, figur, scenario])


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--figur",
        choices=["sirkel", "trekant", "firkant", "svart_sirkel"],
        required=True
    )

    parser.add_argument(
        "--scenario",
        choices=[
            "normal",
            "redusert_lys",
            "skygge",
            "kamera_venstre",
            "kamera_hoyre",
            "kamera_rotasjon"
            
        ],
        required=True
    )

    parser.add_argument(
        "-n",
        "--antall",
        type=int,
        default=ANTALL_STANDARD
    )

    args = parser.parse_args()

    MAPPE.mkdir(exist_ok=True)

    cap = cv2.VideoCapture(DEVICE)

    if not cap.isOpened():
        print("Kunne ikke åpne kameraet")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, BREDDE)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HOYDE)

    start_nr = neste_nummer(args.figur, args.scenario)

    for i in range(args.antall):

        ok, frame = cap.read()

        if not ok:
            continue

        filnavn = (
            f"{args.figur}_"
            f"{args.scenario}_"
            f"{start_nr+i:03d}.jpg"
        )

        sti = MAPPE / filnavn

        cv2.imwrite(str(sti), frame)

        legg_til_metadata(
            filnavn,
            args.figur,
            args.scenario
        )

        print(f"Lagret {filnavn}")

    cap.release()


if __name__ == "__main__":
    main()