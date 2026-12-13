import argparse
import time
from pathlib import Path

import cv2
from picamera2 import Picamera2

ap = argparse.ArgumentParser()
ap.add_argument("navn", nargs="?", default="bilde", help="navn på bildene, f.eks. sirkel")
ap.add_argument("--antall", type=int, default=10, help="antall bilder")
ap.add_argument("--start", type=int, default=30, help="sekunder før første bilde")
ap.add_argument("--intervall", type=float, default=5, help="sekunder mellom bildene")
args = ap.parse_args()

mappe = Path("bilder")
mappe.mkdir(exist_ok=True)

cam = Picamera2()
cam.configure(cam.create_still_configuration(main={"size": (1640, 1232)}))
cam.start()

print(f"Første bilde om {args.start} sekunder...")
time.sleep(args.start)

for i in range(args.antall):
    nr = len(list(mappe.glob(f"{args.navn}_*.jpg"))) + 1
    fil = mappe / f"{args.navn}_{nr:02d}.jpg"
    frame = cam.capture_array()
    cv2.imwrite(str(fil), cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
    print(f"[{i + 1}/{args.antall}] Lagret {fil}")
    if i < args.antall - 1:
        time.sleep(args.intervall)

cam.stop()
cam.close()


# Eksempler på kjøring:

# Ta 10 bilder med standardinnstillinger
# python3 ta_bilde.py

# Ta 20 bilder av en sirkel, start etter 30 sekunder, 5 sek mellom bildene
# python3 ta_bilde.py sirkel --antall 20 --start 30 --intervall 5

# Ta 5 bilder av et sjakkbrett, start etter 10 sekunder, 2 sek mellom bildene
# python3 ta_bilde.py sjakkbrett --antall 5 --start 10 --intervall 2

# Ta 50 bilder til kalibrering, start etter 60 sekunder, 1 sek mellom bildene
# python3 ta_bilde.py kalibrering --antall 50 --start 60 --intervall 1


# Ta 1 bilde med en gang
# python3 ta_bilde.py test --antall 1 --start 0



"""
Bruk:
python3 ta_bilde.py [navn] --antall N --start S --intervall I

Eksempel:
python3 ta_bilde.py sirkel --antall 20 --start 30 --intervall 5


Eksempel:
python3 ta_bilde.py test --antall 1 --start 0


"""