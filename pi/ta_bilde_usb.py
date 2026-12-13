#!/usr/bin/env python3
"""Ta bilder med USB-kamera (LifeCam Studio) på Raspberry Pi.
Bildene lagres i mappen bilder ved siden av scriptet.
Alle bilder får løpenummer, og eksisterende bilder overskrives aldri.

Eksempler:
  python3 ta_bilde_usb.py                  # -> bilder/usb_bilde_01.jpg (så _02, _03 ...)
  python3 ta_bilde_usb.py -f 30            # ett bilde med fokus 30 (13 er best 33cm over bordet, ca 25 cm fra figur / men dette burde testes etter arm er på plass)
  python3 ta_bilde_usb.py --serie          # fokusserie: bilde_fokus_<verdi>_01.jpg
  python3 ta_bilde_usb.py --serie --trinn 15 -n 2   # 15 fokusverdier, 2 bilder hver
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

import cv2

DEVICE = "/dev/video0"   # LifeCam Studio (video0 er Pi-kameraet)
BREDDE = 1280
HOYDE = 720
MAPPE = Path(__file__).resolve().parent / "bilder"


def sett_kontroll(navn, verdi):
    """Setter en v4l2-kontroll. Skriver advarsel hvis kameraet ikke støtter den."""
    res = subprocess.run(
        ["v4l2-ctl", "-d", DEVICE, f"--set-ctrl={navn}={verdi}"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        print(f"Advarsel: kunne ikke sette {navn}={verdi}: {res.stderr.strip()}")


def les_omrade(navn):
    """Leser min, max og step for en kontroll. Returnerer None hvis den ikke finnes."""
    res = subprocess.run(
        ["v4l2-ctl", "-d", DEVICE, "--list-ctrls"],
        capture_output=True, text=True,
    )
    for linje in res.stdout.splitlines():
        if linje.strip().startswith(navn):
            m = re.search(r"min=(-?\d+)\s+max=(-?\d+)\s+step=(\d+)", linje)
            if m:
                return int(m.group(1)), int(m.group(2)), int(m.group(3))
    return None


def fokusverdier(trinn):
    """Jevnt fordelte fokusverdier over kameraets område."""
    omrade = les_omrade("focus_absolute")
    if omrade is None:
        print("Fant ikke fokusområdet, bruker 0-250 med steg 5")
        omrade = (0, 250, 5)
    lav, hoy, steg = omrade
    steg = max(steg, 1)
    verdier = []
    for i in range(trinn):
        v = lav + (hoy - lav) * i / max(trinn - 1, 1)
        v = lav + round((v - lav) / steg) * steg
        if v not in verdier:
            verdier.append(int(v))
    return verdier


def neste_ledige(navn, ending):
    """Finner første filnavn med løpenummer som ikke finnes fra før."""
    i = 1
    while (MAPPE / f"{navn}_{i:02d}.{ending}").exists():
        i += 1
    return MAPPE / f"{navn}_{i:02d}.{ending}"


def skarphet(frame):
    grå = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(grå, cv2.CV_64F).var()


def ta_bilder(cap, navn, ending, antall, ventebilder=10):
    """Kaster noen bilder så kameraet får justert seg, og lagrer deretter 'antall' bilder."""
    for _ in range(ventebilder):
        cap.read()
    for i in range(antall):
        ok, frame = cap.read()
        if not ok:
            print(f"Fikk ikke bilde {i + 1}")
            continue
        fil = neste_ledige(navn, ending)
        cv2.imwrite(str(fil), frame)
        print(f"Lagret {fil.name} ({frame.shape[1]}x{frame.shape[0]}, skarphet {skarphet(frame):.1f})")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-o", "--ut", default="usb_bilde.jpg", help="grunnnavn på filene")
    p.add_argument("-n", "--antall", type=int, default=1, help="antall bilder (per fokusverdi i serie)")
    p.add_argument("-f", "--fokus", type=int, default=None,
                   help="manuell fokusverdi. Utelatt = autofokus")
    p.add_argument("-e", "--eksponering", type=int, default=None,
                   help="manuell eksponering (exposure_time_absolute). Utelatt = auto")
    p.add_argument("--serie", action="store_true",
                   help="ta bilder med flere fokusverdier: bilde_fokus_<verdi>_NN.jpg")
    p.add_argument("--trinn", type=int, default=10,
                   help="antall fokusverdier i serien (standard 10)")
    args = p.parse_args()

    MAPPE.mkdir(exist_ok=True)

    # Eksponering
    if args.eksponering is not None:
        sett_kontroll("auto_exposure", 1)  # 1 = manuell
        sett_kontroll("exposure_time_absolute", args.eksponering)

    # Fokus (ikke-serie)
    if not args.serie:
        if args.fokus is not None:
            sett_kontroll("focus_automatic_continuous", 0)
            sett_kontroll("focus_absolute", args.fokus)
        else:
            sett_kontroll("focus_automatic_continuous", 1)

    cap = cv2.VideoCapture(DEVICE, cv2.CAP_V4L2)
    if not cap.isOpened():
        print(f"Kunne ikke åpne {DEVICE}")
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, BREDDE)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HOYDE)

    if args.serie:
        sett_kontroll("focus_automatic_continuous", 0)
        verdier = fokusverdier(args.trinn)
        print(f"Fokusverdier: {verdier}")
        for v in verdier:
            sett_kontroll("focus_absolute", v)
            time.sleep(1.0)  # gi linsen tid til å flytte seg
            ta_bilder(cap, f"bilde_fokus_{v}", "jpg", args.antall)
    else:
        grunn = Path(args.ut).name
        if "." in grunn:
            navn, _, ending = grunn.rpartition(".")
        else:
            navn, ending = grunn, "jpg"
        ta_bilder(cap, navn, ending, args.antall, ventebilder=20)

    cap.release()


if __name__ == "__main__":
    main()