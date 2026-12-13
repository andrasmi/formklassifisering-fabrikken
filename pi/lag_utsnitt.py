import sys
from pathlib import Path
import cv2

# Bruk:
#   python lag_utsnitt.py bilde1.jpg bilde2.jpg ...          (eget utsnitt per bilde)
#   python lag_utsnitt.py --felles bilde1.jpg bilde2.jpg ... (samme utsnitt på alle)
STORRELSE = 600  # sidelengde i piksler på ferdig utsnitt

args = sys.argv[1:]
felles = "--felles" in args
filer = [Path(a) for a in args if a != "--felles"]
if not filer:
    sys.exit("Oppgi minst ett bilde.")

bilder = []
for f in filer:
    b = cv2.imread(str(f))
    if b is None:
        sys.exit(f"Fant ikke eller kunne ikke lese: {f}")
    bilder.append(b)

def velg(bilde, tittel):
    x, y, w, h = cv2.selectROI(tittel, bilde, showCrosshair=False)
    cv2.destroyAllWindows()
    if w == 0 or h == 0:
        sys.exit("Ingen utsnitt valgt. Dra en firkant og trykk Enter.")
    return x, y, w, h

def kvadrat(bilde, x, y, w, h):
    # Gjør utsnittet kvadratisk rundt midten, innenfor bildet
    H, W = bilde.shape[:2]
    s = min(max(w, h), W, H)
    cx, cy = x + w // 2, y + h // 2
    x0 = min(max(cx - s // 2, 0), W - s)
    y0 = min(max(cy - s // 2, 0), H - s)
    utsnitt = bilde[y0:y0 + s, x0:x0 + s]
    return cv2.resize(utsnitt, (STORRELSE, STORRELSE), interpolation=cv2.INTER_AREA)

if felles:
    midt = bilder[len(bilder) // 2]
    roi = velg(midt, "Marker figuren (brukes på alle), trykk Enter")
    rois = [roi] * len(bilder)
else:
    rois = [velg(b, f"{f.name}: marker figuren, trykk Enter") for f, b in zip(filer, bilder)]

for f, b, roi in zip(filer, bilder, rois):
    ut = f.with_name(f.stem + "_utsnitt.png")
    cv2.imwrite(str(ut), kvadrat(b, *roi))
    print("Lagret:", ut)